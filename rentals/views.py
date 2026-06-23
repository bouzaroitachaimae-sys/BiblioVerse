from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Rental, Reservation
from .serializers import RentalSerializer, ReservationSerializer
from .forms import RentalForm
from books.models import Book
from accounts.models import Notification, User


def _notify(user, message, notif_type='info', sender=None):
    Notification.objects.create(user=user, message=message, notif_type=notif_type, sender=sender)


def _notify_admins(message, notif_type='info'):
    """Send a notification to all admin users."""
    admins = User.objects.filter(role='admin', is_active=True)
    for admin in admins:
        Notification.objects.create(user=admin, message=message, notif_type=notif_type)
    # Also notify superusers who aren't flagged as admin role
    superusers = User.objects.filter(is_superuser=True, is_active=True).exclude(role='admin')
    for su in superusers:
        Notification.objects.create(user=su, message=message, notif_type=notif_type)


# ── MVT Views ──────────────────────────────────────────────────────────────────

@login_required
def mes_emprunts(request):
    # Admins don't have personal rentals page — redirect to admin view
    if request.user.is_admin_role:
        return redirect('admin_emprunts')
    rentals = Rental.objects.filter(user=request.user).select_related('book').order_by('-created_at')
    for r in rentals:
        r.check_late()
    reservations = Reservation.objects.filter(user=request.user, status__in=['pending','notified']).select_related('book')
    return render(request, 'rentals/liste.html', {'rentals': rentals, 'reservations': reservations})


@login_required
def emprunter(request, book_pk):
    # Admins cannot borrow books
    if request.user.is_admin_role:
        messages.error(request, 'Les administrateurs ne peuvent pas emprunter de livres.')
        return redirect('detail_livre', pk=book_pk)

    book = get_object_or_404(Book, pk=book_pk)
    if not book.is_available:
        messages.error(request, 'Ce livre n\'est pas disponible.')
        return redirect('detail_livre', pk=book_pk)

    form = RentalForm(request.POST or None, book=book)
    if request.method == 'POST' and form.is_valid():
        rental            = form.save(commit=False)
        rental.user       = request.user
        rental.book       = book
        rental.save()
        book.is_available = False
        book.save(update_fields=['is_available'])

        # Notify the user
        _notify(request.user,
                f'Emprunt confirmé : "{book.title}" du {rental.start_date} au {rental.end_date} — {rental.total_price} DH.',
                'success')
        # Notify all admins
        _notify_admins(
            f'Nouvel emprunt : {request.user.get_full_name() or request.user.username} a emprunté "{book.title}" du {rental.start_date} au {rental.end_date}.',
            'info',
        )
        messages.success(request, f'"{book.title}" emprunté avec succès !')
        return redirect('mes_emprunts')

    return render(request, 'rentals/emprunter.html', {'form': form, 'book': book})


@login_required
def retourner(request, pk):
    # Only the borrower can return a book (not admin)
    rental = get_object_or_404(Rental, pk=pk, user=request.user)
    if request.method == 'POST':
        rental.mark_returned()
        _notify(request.user, f'"{rental.book.title}" retourné avec succès.', 'success')
        _notify_admins(
            f'Retour : {request.user.get_full_name() or request.user.username} a retourné "{rental.book.title}".',
            'info',
        )
        messages.success(request, 'Livre retourné. Merci !')
        return redirect('mes_emprunts')
    return render(request, 'rentals/confirmer_retour.html', {'rental': rental})


@login_required
def reserver(request, book_pk):
    # Admins cannot reserve books
    if request.user.is_admin_role:
        messages.error(request, 'Les administrateurs ne peuvent pas réserver de livres.')
        return redirect('detail_livre', pk=book_pk)

    book = get_object_or_404(Book, pk=book_pk)
    if book.is_available:
        messages.info(request, 'Ce livre est disponible — vous pouvez l\'emprunter directement.')
        return redirect('emprunter', book_pk=book_pk)

    existing = Reservation.objects.filter(user=request.user, book=book, status__in=['pending','notified']).first()
    if existing:
        messages.warning(request, 'Vous avez déjà une réservation en attente pour ce livre.')
        return redirect('detail_livre', pk=book_pk)

    if request.method == 'POST':
        active_rental     = book.active_rental()
        reserved_for_date = active_rental.end_date if active_rental else None
        Reservation.objects.create(user=request.user, book=book, reserved_for_date=reserved_for_date, status='pending')
        queue_position = Reservation.objects.filter(book=book, status='pending').count()
        _notify(request.user,
                f'Réservation confirmée pour "{book.title}". Vous êtes en position {queue_position} dans la file d\'attente.',
                'info')
        messages.success(request, f'Réservation enregistrée ! Vous serez notifié dès que "{book.title}" sera disponible.')
        return redirect('detail_livre', pk=book_pk)

    active_rental = book.active_rental()
    queue_count   = Reservation.objects.filter(book=book, status='pending').count()
    return render(request, 'rentals/reserver.html', {
        'book': book, 'active_rental': active_rental, 'queue_count': queue_count,
    })


@login_required
def annuler_reservation(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk, user=request.user)
    if request.method == 'POST':
        reservation.cancel()
        messages.info(request, 'Réservation annulée.')
    return redirect('mes_emprunts')


@login_required
def admin_emprunts(request):
    if not request.user.is_admin_role:
        messages.error(request, 'Accès refusé.')
        return redirect('accueil')

    rentals      = Rental.objects.select_related('book','user').all().order_by('-created_at')
    reservations = Reservation.objects.select_related('book','user').filter(status__in=['pending','notified']).order_by('created_at')

    for r in rentals:
        r.check_late()

    # Check for late rentals and notify admins who haven't been notified
    late_rentals = rentals.filter(status='late')
    for r in late_rentals:
        already = Notification.objects.filter(
            message__contains=r.book.title,
            notif_type='warning',
        ).exists()
        if not already:
            _notify_admins(
                f'Retard : "{r.book.title}" emprunté par {r.user.get_full_name() or r.user.username} était dû le {r.end_date}.',
                'warning',
            )

    stats = {
        'total':        rentals.count(),
        'active':       rentals.filter(status='active').count(),
        'late':         rentals.filter(status='late').count(),
        'returned':     rentals.filter(status='returned').count(),
        'reservations': reservations.count(),
        'revenue':      sum(r.total_price for r in rentals.filter(status='returned')),
    }
    return render(request, 'rentals/admin.html', {
        'rentals': rentals, 'reservations': reservations, 'stats': stats,
    })


# ── API Views ──────────────────────────────────────────────────────────────────

class RentalViewSet(viewsets.ModelViewSet):
    serializer_class   = RentalSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = Rental.objects.select_related('book','user').all()
        if not self.request.user.is_admin_role:
            qs = qs.filter(user=self.request.user)
        return qs.order_by('-created_at')

    def perform_create(self, serializer):
        if self.request.user.is_admin_role:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('Les administrateurs ne peuvent pas emprunter de livres.')
        rental = serializer.save(user=self.request.user)
        _notify(self.request.user, f'Emprunt confirmé : "{rental.book.title}".', 'success')
        _notify_admins(f'Nouvel emprunt par {self.request.user.username} : "{rental.book.title}".', 'info')

    @action(detail=True, methods=['post'])
    def retourner(self, request, pk=None):
        rental = self.get_object()
        if rental.user != request.user and not request.user.is_admin_role:
            return Response({'detail': 'Non autorisé.'}, status=status.HTTP_403_FORBIDDEN)
        if rental.status == 'returned':
            return Response({'detail': 'Déjà retourné.'}, status=status.HTTP_400_BAD_REQUEST)
        rental.mark_returned()
        _notify(rental.user, f'"{rental.book.title}" retourné avec succès.', 'success')
        return Response(RentalSerializer(rental).data)


class ReservationViewSet(viewsets.ModelViewSet):
    serializer_class   = ReservationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = Reservation.objects.select_related('book','user').all()
        if not self.request.user.is_admin_role:
            qs = qs.filter(user=self.request.user)
        return qs.order_by('created_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def annuler(self, request, pk=None):
        reservation = self.get_object()
        reservation.cancel()
        return Response({'detail': 'Réservation annulée.'})
