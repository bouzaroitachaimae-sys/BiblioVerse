import json
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Book, Category, Review
from .serializers import BookListSerializer, BookDetailSerializer, CategorySerializer, ReviewSerializer
from .forms import BookForm, ReviewForm


# ── MVT Views ──────────────────────────────────────────────────────────────────

def accueil(request):
    featured   = Book.objects.filter(is_featured=True).order_by('-created_at')[:8]
    recent     = Book.objects.order_by('-created_at')[:6]
    categories = Category.objects.all()
    return render(request, 'books/accueil.html', {'featured': featured, 'recent': recent, 'categories': categories})


def catalogue(request):
    qs         = Book.objects.select_related('category').all()
    categories = Category.objects.all()
    q          = request.GET.get('q', '')
    cat_slug   = request.GET.get('categorie', '')
    dispo      = request.GET.get('disponible', '')
    if q:        qs = qs.filter(Q(title__icontains=q) | Q(author__icontains=q))
    if cat_slug: qs = qs.filter(category__slug=cat_slug)
    if dispo == '1': qs = qs.filter(is_available=True)
    return render(request, 'books/catalogue.html', {
        'books': qs, 'categories': categories,
        'q': q, 'cat_slug': cat_slug, 'dispo': dispo, 'total': qs.count(),
    })


def detail_livre(request, pk):
    book        = get_object_or_404(Book, pk=pk)
    reviews     = book.reviews.select_related('user').all()
    user_review = reviews.filter(user=request.user).first() if request.user.is_authenticated else None
    review_form = ReviewForm()
    active_rental = book.active_rental()
    from rentals.models import Reservation
    reservations_count = book.reservations.filter(status='pending').count()
    user_reservation   = None
    if request.user.is_authenticated:
        user_reservation = book.reservations.filter(user=request.user, status='pending').first()
    if request.method == 'POST' and request.user.is_authenticated:
        if 'review_submit' in request.POST:
            if user_review:
                messages.warning(request, 'Vous avez déjà laissé un avis pour ce livre.')
            else:
                review_form = ReviewForm(request.POST)
                if review_form.is_valid():
                    r = review_form.save(commit=False)
                    r.book = book
                    r.user = request.user
                    r.save()
                    messages.success(request, 'Votre avis a été publié.')
                    return redirect('detail_livre', pk=pk)
    return render(request, 'books/detail.html', {
        'book':               book,
        'reviews':            reviews,
        'review_form':        review_form,
        'user_review':        user_review,
        'active_rental':      active_rental,
        'reservations_count': reservations_count,
        'user_reservation':   user_reservation,
    })


@login_required
def ajouter_livre(request):
    if not request.user.is_admin_role:
        messages.error(request, 'Accès refusé.')
        return redirect('accueil')
    form = BookForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Livre ajouté avec succès.')
        return redirect('catalogue')
    return render(request, 'books/form_livre.html', {'form': form, 'action': 'Ajouter'})


@login_required
def modifier_livre(request, pk):
    if not request.user.is_admin_role:
        messages.error(request, 'Accès refusé.')
        return redirect('accueil')
    book = get_object_or_404(Book, pk=pk)
    form = BookForm(request.POST or None, request.FILES or None, instance=book)
    if request.method == 'POST' and form.is_valid():
        # Vérifier si le livre a un emprunt actif
        active_rental = book.active_rental()
        if active_rental and form.cleaned_data.get('is_available'):
            messages.error(request, f'Impossible de marquer ce livre comme disponible — il est emprunté par {active_rental.user.get_full_name() or active_rental.user.username} jusqu\'au {active_rental.end_date.strftime("%d/%m/%Y")}.')
            return render(request, 'books/form_livre.html', {'form': form, 'action': 'Modifier', 'book': book})
        form.save()
        messages.success(request, 'Livre mis à jour.')
        return redirect('detail_livre', pk=pk)
    return render(request, 'books/form_livre.html', {'form': form, 'action': 'Modifier', 'book': book})


@login_required
def supprimer_livre(request, pk):
    if not request.user.is_admin_role:
        messages.error(request, 'Accès refusé.')
        return redirect('accueil')
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        book.delete()
        messages.success(request, 'Livre supprimé.')
        return redirect('catalogue')
    return render(request, 'books/confirmer_suppression.html', {'book': book})


@login_required
def modifier_review(request, pk):
    review = get_object_or_404(Review, pk=pk, user=request.user)
    form = ReviewForm(request.POST or None, instance=review)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Avis modifié avec succès.')
        return redirect('detail_livre', pk=review.book.pk)
    return render(request, 'books/modifier_review.html', {'form': form, 'review': review})


@login_required
def supprimer_review(request, pk):
    review = get_object_or_404(Review, pk=pk, user=request.user)
    book_pk = review.book.pk
    if request.method == 'POST':
        review.delete()
        messages.success(request, 'Avis supprimé.')
        return redirect('detail_livre', pk=book_pk)
    return render(request, 'books/confirmer_suppression_review.html', {'review': review})


# ── API Views ──────────────────────────────────────────────────────────────────

class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_authenticated and request.user.is_admin_role


class CategoryViewSet(viewsets.ModelViewSet):
    queryset           = Category.objects.all()
    serializer_class   = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    lookup_field       = 'slug'


class BookViewSet(viewsets.ModelViewSet):
    queryset           = Book.objects.select_related('category').prefetch_related('reviews').all()
    permission_classes = [IsAdminOrReadOnly]
    filter_backends    = [filters.SearchFilter, filters.OrderingFilter]
    search_fields      = ['title', 'author', 'isbn']
    ordering_fields    = ['title', 'price_per_day', 'created_at']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return BookDetailSerializer
        return BookListSerializer

    def get_queryset(self):
        qs       = super().get_queryset()
        category = self.request.query_params.get('category')
        avail    = self.request.query_params.get('available')
        featured = self.request.query_params.get('featured')
        if category: qs = qs.filter(category__slug=category)
        if avail == 'true': qs = qs.filter(is_available=True)
        if featured == 'true': qs = qs.filter(is_featured=True)
        return qs

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def review(self, request, pk=None):
        book = self.get_object()
        if Review.objects.filter(book=book, user=request.user).exists():
            return Response({'detail': 'Vous avez déjà laissé un avis.'}, status=status.HTTP_400_BAD_REQUEST)
        s = ReviewSerializer(data=request.data, context={'request': request})
        if s.is_valid():
            s.save(book=book)
            return Response(s.data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class ReviewViewSet(viewsets.ModelViewSet):
    queryset           = Review.objects.select_related('book', 'user').all()
    serializer_class   = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


# ── Chatbot Luna ──────────────────────────────────────────────────────────────

@login_required
def chatbot_api(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST only'}, status=405)
    try:
        from groq import Groq
        data    = json.loads(request.body)
        message = data.get('message', '')
        client  = Groq(api_key='cle ici')
        response = client.chat.completions.create(
            model    = 'llama-3.3-70b-versatile',
            messages = [
                {
                    'role':    'system',
                    'content': "Tu es Luna, la bibliothécaire virtuelle de BiblioVerse. Tu recommandes des livres selon l'humeur et les envies de l'utilisateur. Réponds TOUJOURS en français. Sois chaleureuse et concise (3-4 phrases max). Recommande 1-2 livres si pertinent."
                },
                {
                    'role':    'user',
                    'content': message
                }
            ],
            max_tokens = 400,
        )
        return JsonResponse({'reply': response.choices[0].message.content})
    except Exception as e:
        return JsonResponse({'reply': f'Erreur : {str(e)}'})