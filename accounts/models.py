from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = [('user', 'Utilisateur'), ('admin', 'Administrateur')]
    role   = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    phone  = models.CharField(max_length=20, blank=True)
    bio    = models.TextField(blank=True)

    def __str__(self):
        return f'{self.get_full_name() or self.username} ({self.role})'

    @property
    def is_admin_role(self):
        return self.role == 'admin' or self.is_staff


class Notification(models.Model):
    TYPE_CHOICES = [('info','Info'),('success','Succès'),('warning','Avertissement'),('error','Erreur')]
    user         = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    sender       = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='sent_notifications')
    message      = models.TextField()
    notif_type   = models.CharField(max_length=10, choices=TYPE_CHOICES, default='info')
    is_read      = models.BooleanField(default=False)
    # If the notification is a message from admin, allow a reply
    reply        = models.TextField(blank=True)
    replied_at   = models.DateTimeField(null=True, blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'[{self.notif_type}] {self.user.username}: {self.message[:50]}'


class PasswordResetToken(models.Model):
    user       = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reset_tokens')
    token      = models.CharField(max_length=64, unique=True)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Jeton de réinitialisation'

    def __str__(self):
        return f'Reset token for {self.user.username}'
