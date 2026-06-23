from django.db import models
from django.utils import timezone
from decimal import Decimal


class Rental(models.Model):
    STATUS_CHOICES = [
        ('active',    'Actif'),
        ('late',      'En retard'),
        ('returned',  'Retourné'),
        ('cancelled', 'Annulé'),
    ]
    user        = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='rentals')
    book        = models.ForeignKey('books.Book',    on_delete=models.CASCADE, related_name='rentals')
    start_date  = models.DateField(verbose_name='Date de début')
    end_date    = models.DateField(verbose_name='Date de retour prévue')
    returned_at = models.DateField(null=True, blank=True)
    status      = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} — {self.book.title} ({self.status})'

    @property
    def duration_days(self):
        return max(1, (self.end_date - self.start_date).days)

    @property
    def total_price(self):
        return Decimal(self.duration_days) * self.book.price_per_day

    def check_late(self):
        if self.status == 'active' and self.end_date < timezone.now().date():
            self.status = 'late'
            self.save(update_fields=['status'])
            from accounts.models import Notification
            Notification.objects.create(
                user       = self.user,
                message    = f'Le retour de "{self.book.title}" était prévu le {self.end_date}. Merci de le rapporter rapidement pour éviter des frais supplémentaires.',
                notif_type = 'warning',
            )
        return self

    def mark_returned(self):
        self.status      = 'returned'
        self.returned_at = timezone.now().date()
        self.book.is_available = True
        self.book.save(update_fields=['is_available'])
        self.save(update_fields=['status','returned_at'])
        # Notify first person on the reservation queue
        _notify_next_reservation(self.book)


class Reservation(models.Model):
    """
    A user reserves a book that is currently unavailable.
    When the book is returned, the first person in the queue is notified.
    """
    STATUS_CHOICES = [
        ('pending',   'En attente'),
        ('notified',  'Notifié'),
        ('fulfilled', 'Satisfait'),
        ('cancelled', 'Annulé'),
    ]
    user               = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='reservations')
    book               = models.ForeignKey('books.Book',    on_delete=models.CASCADE, related_name='reservations')
    reserved_for_date  = models.DateField(verbose_name='Disponible à partir du', null=True, blank=True)
    status             = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at         = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering        = ['created_at']
        unique_together = [['user','book','status']]  # one active reservation per user per book

    def __str__(self):
        return f'{self.user.username} → "{self.book.title}" (réservation {self.status})'

    def cancel(self):
        self.status = 'cancelled'
        self.save(update_fields=['status'])


def _notify_next_reservation(book):
    """When a book is returned, notify the first person waiting."""
    from accounts.models import Notification
    next_res = book.reservations.filter(status='pending').order_by('created_at').first()
    if next_res:
        next_res.status            = 'notified'
        next_res.reserved_for_date = timezone.now().date()
        next_res.save(update_fields=['status','reserved_for_date'])
        Notification.objects.create(
            user       = next_res.user,
            message    = f'Bonne nouvelle ! "{book.title}" est maintenant disponible. Vous pouvez l\'emprunter dès maintenant.',
            notif_type = 'success',
        )
