from django.contrib import admin
from .models import UserBlock

# Register your models here.

@admin.register(UserBlock)
class UserBlockAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'blocked_by',
        'blocked_at',
        'is_blocked',
        'unblocked_by',
        'unblocked_at',
    )

    list_filter = (
        'blocked_at',
        'unblocked_at',
    )

    search_fields = (
        'user__username',
        'user__email',
        'reason',
    )

    readonly_fields = (
        'user',
        'blocked_by',
        'reason',
        'blocked_at',
        'unblocked_by',
        'unblocked_at',
        'unblock_reason',
    )

    @admin.display(boolean=True, description='Blocked')
    def is_blocked(self, obj):
        return obj.is_blocked

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False