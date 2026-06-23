from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Category(models.Model):
    name        = models.CharField(max_length=100, unique=True)
    slug        = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    icon        = models.CharField(max_length=10, blank=True)

    class Meta:
        verbose_name_plural = 'Catégories'
        ordering = ['name']

    def __str__(self):
        return self.name


class Book(models.Model):
    title         = models.CharField(max_length=255)
    author        = models.CharField(max_length=255)
    category      = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='books')
    description   = models.TextField(blank=True)
    cover_image   = models.ImageField(upload_to='covers/', blank=True, null=True)
    isbn          = models.CharField(max_length=20, blank=True)
    pages         = models.PositiveIntegerField(default=0)
    language      = models.CharField(max_length=50, default='Français')
    price_per_day = models.DecimalField(max_digits=6, decimal_places=2, validators=[MinValueValidator(0)])
    is_available  = models.BooleanField(default=True)
    is_featured   = models.BooleanField(default=False)
    created_at    = models.DateTimeField(auto_now_add=True)
    updated_at    = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} — {self.author}'

    @property
    def average_rating(self):
        reviews = self.reviews.all()
        if not reviews:
            return 0
        return round(sum(r.rating for r in reviews) / len(reviews), 1)

    @property
    def review_count(self):
        return self.reviews.count()

    def active_rental(self):
        """Returns the current active/late rental for this book, or None."""
        return self.rentals.filter(status__in=['active', 'late']).select_related('user').first()


class Review(models.Model):
    book    = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='reviews')
    user    = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='reviews')
    rating  = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    title   = models.CharField(max_length=200, blank=True)
    body    = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering        = ['-created_at']
        unique_together = [['book', 'user']]

    def __str__(self):
        return f'{self.user.username} → {self.book.title} ({self.rating}/5)'
