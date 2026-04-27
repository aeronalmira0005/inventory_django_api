from django.contrib import admin
from .models import Token

@admin.register(Token)
class TokenAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'expires_at', 'is_active')
    list_filter = ('is_active', 'created_at', 'expires_at')
    search_fields = ('user__username', 'user__email', 'access_token')
    readonly_fields = ('access_token', 'refresh_token', 'created_at')
    ordering = ('-created_at',)

    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Token Details', {
            'fields': ('access_token', 'refresh_token', 'created_at', 'expires_at', 'is_active')
        }),
    )
