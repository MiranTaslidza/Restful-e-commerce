from django.db import models
from django.conf import settings


class UserManagementPermission(models.Model):

    class Meta:
        managed = False
        default_permissions = ()

        permissions = [
            ('view_dashboard', 'Can view management dashboard'),
            ('view_customers', 'Can view customers'),
            ('view_employees', 'Can view employees'),
            ('add_employee', 'Can add employee'),
            ('change_employee', 'Can change employee'),
            ('assign_employee_roles', 'Can assign employee roles'),
            ('block_user', 'Can block user'),
            ('unblock_user', 'Can unblock user'),
        ]
        
# blokiranje korisnika
class UserBlock(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='user_blocks',
    )

    blocked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='performed_blocks',
    )

    reason = models.TextField()

    blocked_at = models.DateTimeField(
        auto_now_add=True,
    )

    unblocked_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    unblocked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='performed_unblocks',
    )

    unblock_reason = models.TextField(
        blank=True,
    )

    @property
    def is_blocked(self):
        return self.unblocked_at is None

    class Meta:
        ordering = ['-blocked_at']

    def __str__(self):
        return f'{self.user.username} - {self.blocked_at}'