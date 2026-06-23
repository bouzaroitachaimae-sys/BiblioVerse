from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.utils.crypto import get_random_string
from django.utils import timezone
from datetime import timedelta
from rest_framework import generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .models import User, Notification, PasswordResetToken
from .serializers import UserSerializer, RegisterSerializer, NotificationSerializer
from .forms import (LoginForm, RegisterForm, ProfileEditForm, ChangePasswordForm,
                    PasswordResetRequestForm, PasswordResetConfirmForm,
                    AdminMessageForm, ReplyForm)


# ── Auth ───────────────────────────────────────────────────────────────────────

def connexion(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = authenticate(request, username=form.cleaned_data['username'], password=form.cleaned_data['password'])
        if user:
            login(request, user)
            messages.success(request, f'Bienvenue, {user.get_full_name() or user.username} !')
            return redirect(request.GET.get('next', 'dashboard'))
        form.add_error(None, 'Identifiants incorrects.')
    return render(request, 'accounts/connexion.html', {'form': form})


def inscription(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Compte créé avec succès !')
        return redirect('dashboard')
    return render(request, 'accounts/inscription.html', {'form': form})


@require_POST
def deconnexion(request):
    logout(request)
    messages.info(request, 'Vous avez été déconnecté.')
    return redirect('accueil')


# ── Password Reset ─────────────────────────────────────────────────────────────

def mot_de_passe_oublie(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = PasswordResetRequestForm(request.POST or None)
    sent = False
    if request.method == 'POST' and form.is_valid():
        email = form.cleaned_data['email']
        try:
            user = User.objects.get(email=email)
            PasswordResetToken.objects.filter(user=user).delete()
            token = PasswordResetToken.objects.create(
                user=user,
                token=get_random_string(64),
                expires_at=timezone.now() + timedelta(hours=1),
            )
            reset_url = request.build_absolute_uri(f'/comptes/reinitialiser/{token.token}/')
            print(f'\n{"="*60}\nREINITIALISATION pour {user.username}\nLien : {reset_url}\n{"="*60}\n')
        except User.DoesNotExist:
            pass
        sent = True
    return render(request, 'accounts/mot_de_passe_oublie.html', {'form': form, 'sent': sent})


def reinitialiser_mot_de_passe(request, token):
    token_obj = get_object_or_404(PasswordResetToken, token=token)
    if token_obj.expires_at < timezone.now():
        token_obj.delete()
        messages.error(request, 'Ce lien a expiré.')
        return redirect('mot_de_passe_oublie')
    form = PasswordResetConfirmForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = token_obj.user
        user.set_password(form.cleaned_data['password'])
        user.save()
        token_obj.delete()
        login(request, user)
        messages.success(request, 'Mot de passe réinitialisé avec succès.')
        return redirect('dashboard')
    return render(request, 'accounts/reinitialiser_mdp.html', {
        'form': form, 'token': token, 'username': token_obj.user.username,
    })


# ── Dashboard ──────────────────────────────────────────────────────────────────

@login_required
def tableau_de_bord(request):
    if request.user.is_admin_role:
        return redirect('admin_emprunts')
    from rentals.models import Rental, Reservation
    rentals      = Rental.objects.filter(user=request.user).select_related('book').order_by('-created_at')
    reservations = Reservation.objects.filter(user=request.user, status='pending').select_related('book').order_by('reserved_for_date')
    all_notifs   = request.user.notifications.all()
    notifs       = all_notifs[:10]
    context = {
        'rentals':        rentals,
        'reservations':   reservations,
        'notifs':         notifs,
        'unread_count':   all_notifs.filter(is_read=False).count(),
        'active_count':   rentals.filter(status='active').count(),
        'late_count':     rentals.filter(status='late').count(),
        'returned_count': rentals.filter(status='returned').count(),
        'total_spent':    sum(r.total_price for r in rentals),
    }
    return render(request, 'accounts/dashboard.html', context)


# ── Profile ────────────────────────────────────────────────────────────────────

@login_required
def mon_profil(request):
    from rentals.models import Rental
    from books.models import Review
    profile_form  = ProfileEditForm(request.POST or None, request.FILES or None, instance=request.user)
    password_form = ChangePasswordForm(request.POST or None)
    tab = request.GET.get('tab', 'info')

    if request.method == 'POST':
        if 'save_profile' in request.POST and profile_form.is_valid():
            profile_form.save()
            messages.success(request, 'Profil mis à jour.')
            return redirect('mon_profil')
        if 'change_password' in request.POST and password_form.is_valid():
            if not request.user.check_password(password_form.cleaned_data['old_password']):
                password_form.add_error('old_password', 'Mot de passe actuel incorrect.')
            else:
                request.user.set_password(password_form.cleaned_data['new_password'])
                request.user.save()
                update_session_auth_hash(request, request.user)
                messages.success(request, 'Mot de passe modifié avec succès.')
                return redirect('mon_profil')

    rentals = Rental.objects.filter(user=request.user).select_related('book').order_by('-created_at')
    reviews = Review.objects.filter(user=request.user).select_related('book').order_by('-created_at')
    return render(request, 'accounts/profil.html', {
        'profile_form':   profile_form,
        'password_form':  password_form,
        'rentals':        rentals,
        'reviews':        reviews,
        'tab':            tab,
        'profile_user':   request.user,
        'is_own_profile': True,
    })


@login_required
def profil_utilisateur(request, pk):
    if not request.user.is_admin_role:
        messages.error(request, 'Accès refusé.')
        return redirect('accueil')
    from rentals.models import Rental
    from books.models import Review
    profile_user = get_object_or_404(User, pk=pk)
    tab = request.GET.get('tab', 'rentals')

    msg_form = AdminMessageForm(request.POST or None)
    if request.method == 'POST' and 'send_message' in request.POST and msg_form.is_valid():
        Notification.objects.create(
            user       = profile_user,
            sender     = request.user,
            message    = msg_form.cleaned_data['message'],
            notif_type = msg_form.cleaned_data['notif_type'],
        )
        messages.success(request, f'Message envoyé à {profile_user.get_full_name() or profile_user.username}.')
        return redirect(f'{request.path}?tab=message')

    rentals     = Rental.objects.filter(user=profile_user).select_related('book').order_by('-created_at')
    reviews     = Review.objects.filter(user=profile_user).select_related('book').order_by('-created_at')
    sent_notifs = Notification.objects.filter(user=profile_user, sender__isnull=False).order_by('-created_at')

    return render(request, 'accounts/profil_utilisateur.html', {
        'profile_user':   profile_user,
        'rentals':        rentals,
        'reviews':        reviews,
        'sent_notifs':    sent_notifs,
        'msg_form':       msg_form,
        'tab':            tab,
        'is_own_profile': False,
    })


@login_required
def liste_utilisateurs(request):
    if not request.user.is_admin_role:
        messages.error(request, 'Accès refusé.')
        return redirect('accueil')
    users = User.objects.exclude(pk=request.user.pk).order_by('username')
    return render(request, 'accounts/liste_utilisateurs.html', {'users': users})


# ── Notifications ──────────────────────────────────────────────────────────────

@login_required
def notifications_view(request):
    notifs = request.user.notifications.all()
    notifs.filter(is_read=False).update(is_read=True)
    return render(request, 'accounts/notifications.html', {'notifs': notifs})


@login_required
def detail_notification(request, pk):
    notif = get_object_or_404(Notification, pk=pk, user=request.user)
    notif.is_read = True
    notif.save(update_fields=['is_read'])

    reply_form = ReplyForm(request.POST or None)
    if request.method == 'POST' and notif.sender and reply_form.is_valid():
        notif.reply      = reply_form.cleaned_data['reply']
        notif.replied_at = timezone.now()
        notif.save(update_fields=['reply', 'replied_at'])
        Notification.objects.create(
            user       = notif.sender,
            sender     = request.user,
            message    = f'Réponse de {request.user.get_full_name() or request.user.username} : "{notif.reply}"',
            notif_type = 'info',
        )
        messages.success(request, 'Réponse envoyée.')
        return redirect('detail_notification', pk=pk)

    return render(request, 'accounts/detail_notification.html', {
        'notif':      notif,
        'reply_form': reply_form,
    })


@login_required
def notifications_json(request):
    notifs = request.user.notifications.all()[:15]
    data = [{
        'id':      n.id,
        'message': n.message,
        'type':    n.notif_type,
        'is_read': n.is_read,
        'time':    n.created_at.strftime('%d/%m %H:%M'),
        'url':     f'/comptes/notifications/{n.id}/',
    } for n in notifs]
    unread = request.user.notifications.filter(is_read=False).count()
    return JsonResponse({'notifications': data, 'unread': unread})


@login_required
@require_POST
def mark_one_read(request, pk):
    notif = get_object_or_404(Notification, pk=pk, user=request.user)
    notif.is_read = True
    notif.save(update_fields=['is_read'])
    return JsonResponse({'ok': True, 'unread': request.user.notifications.filter(is_read=False).count()})


@login_required
@require_POST
def mark_all_read(request):
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return JsonResponse({'ok': True, 'unread': 0})


# ── API Views ──────────────────────────────────────────────────────────────────

class RegisterAPIView(generics.CreateAPIView):
    queryset           = User.objects.all()
    serializer_class   = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class ProfileAPIView(generics.RetrieveUpdateAPIView):
    serializer_class   = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_object(self):
        return self.request.user


class NotificationListAPIView(generics.ListAPIView):
    serializer_class   = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self):
        return self.request.user.notifications.all()


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mark_notifications_read(request):
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return Response({'detail': 'Notifications marquées comme lues.'})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def me(request):
    return Response(UserSerializer(request.user).data)