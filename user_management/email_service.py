from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone


def send_account_blocked_email(user_block):

    user = user_block.user

    blocked_at = timezone.localtime(
        user_block.blocked_at
    ).strftime('%d.%m.%Y. %H:%M:%S %Z')

    message = (
        f'Hello {user.username},\n\n'
        'Your Restful E-commerce account has been blocked.\n\n'
        f'Blocking time: {blocked_at}\n\n'
        f'Blocking reason: {user_block.reason}\n\n'
        'You cannot sign in while your account is blocked.\n\n'
        'If you believe this action was taken in error, '
        'please contact customer support.\n\n'
        'Restful E-commerce Security Team'
    )

    return send_mail(
        subject='Your account has been blocked',
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )
    
    
def send_account_unblocked_email(user_block):

    user = user_block.user

    unblocked_at = timezone.localtime(
        user_block.unblocked_at
    ).strftime('%d.%m.%Y. %H:%M:%S %Z')

    reason = (
        f'Unblocking reason: {user_block.unblock_reason}\n\n'
        if user_block.unblock_reason else ''
    )

    message = (
        f'Hello {user.username},\n\n'
        'Your Restful E-commerce account has been unblocked.\n\n'
        f'Unblocking time: {unblocked_at}\n\n'
        f'{reason}'
        'You can sign in again if your account is otherwise active.\n\n'
        'If you need additional assistance, '
        'please contact customer support.\n\n'
        'Restful E-commerce Security Team'
    )

    return send_mail(
        subject='Your account has been unblocked',
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )