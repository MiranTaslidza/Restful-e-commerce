from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone

import logging

from .email_service import (
    send_account_blocked_email,
    send_account_unblocked_email,
)

logger = logging.getLogger(__name__)

from .models import UserBlock


User = get_user_model()

# blokada korisnika
@transaction.atomic
def block_user(user, blocked_by, reason):

    # Provjera dozvole za blokiranje.
    if not blocked_by.has_perm('user_management.block_user'):
        raise PermissionDenied(
            'You do not have permission to block users.'
        )

    # Zaključavanje korisničkog zapisa tijekom transakcije.
    user = User.objects.select_for_update().get(pk=user.pk)

    # Administrator ne može blokirati samoga sebe.
    if user.pk == blocked_by.pk:
        raise ValidationError(
            'You cannot block your own account.'
        )

    # Superuser ne može biti blokiran.
    if user.is_superuser:
        raise PermissionDenied(
            'A superuser cannot be blocked.'
        )

    # Administrator ne može blokirati drugog administratora
    # ili direktora. Superuser može.
    if not blocked_by.is_superuser:
        if user.is_staff or user.groups.filter(
            name__in=['Administrator', 'Director']
        ).exists():
            raise PermissionDenied(
                'You cannot block this user.'
            )

    # Provjera postojeće aktivne blokade.
    if UserBlock.objects.filter(
        user=user,
        unblocked_at__isnull=True,
    ).exists():
        raise ValidationError(
            'This user is already blocked.'
        )

    # Razlog blokiranja je obavezan.
    reason = reason.strip()

    if not reason:
        raise ValidationError(
            'A blocking reason is required.'
        )

    user_block = UserBlock.objects.create(
        user=user,
        blocked_by=blocked_by,
        reason=reason,
    )

    transaction.on_commit(
        lambda: send_block_notification(user_block)
    )

    return user_block
    
    
# deblokada korisnika
@transaction.atomic
def unblock_user(user, unblocked_by, reason=''):

    # Provjera dozvole za deblokiranje.
    if not unblocked_by.has_perm('user_management.unblock_user'):
        raise PermissionDenied(
            'You do not have permission to unblock users.'
        )

    # Zaključavanje korisničkog zapisa tijekom transakcije.
    user = User.objects.select_for_update().get(pk=user.pk)

    # Administrator ne može deblokirati samoga sebe.
    if user.pk == unblocked_by.pk:
        raise ValidationError(
            'You cannot unblock your own account.'
        )

    # Zaštita korisnika s višim ovlastima.
    if not unblocked_by.is_superuser:
        if user.is_superuser or user.is_staff or user.groups.filter(
            name__in=['Administrator', 'Director']
        ).exists():
            raise PermissionDenied(
                'You cannot unblock this user.'
            )

    # Dohvaćanje aktivne blokade.
    user_block = UserBlock.objects.filter(
        user=user,
        unblocked_at__isnull=True,
    ).first()

    # Provjera postoji li aktivna blokada.
    if user_block is None:
        raise ValidationError(
            'This user is not blocked.'
        )

    # Evidentiranje deblokiranja korisnika.
    user_block.unblocked_at = timezone.now()
    user_block.unblocked_by = unblocked_by
    user_block.unblock_reason = reason.strip()

    # Spremanje izmijenjenih podataka.
    user_block.save(
        update_fields=[
            'unblocked_at',
            'unblocked_by',
            'unblock_reason',
        ]
    )
    
    transaction.on_commit(
    lambda: send_unblock_notification(user_block)
    )

    return user_block

# funkcija za provjeru blokade
def is_user_blocked(user):

    if not user.is_authenticated:
        return False

    return UserBlock.objects.filter(
        user_id=user.pk,
        unblocked_at__isnull=True,
    ).exists()
    
    
def send_block_notification(user_block):
    try:
        send_account_blocked_email(user_block)
    except Exception:
        logger.exception('Failed to send account blocked email.')


def send_unblock_notification(user_block):
    try:
        send_account_unblocked_email(user_block)
    except Exception:
        logger.exception('Failed to send account unblocked email.')