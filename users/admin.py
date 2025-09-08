from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    model = User
    list_display = ('email', 'full_name', 'role', 'is_active', 'is_staff', 'created_at', 'last_login')
    ordering = ('-created_at',)

    # поля только для просмотра (не редактируются)
    readonly_fields = ('created_at', 'last_login', 'date_joined')

    # наборы полей на странице изменения пользователя
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Персональные данные', {'fields': ('full_name',)}),
        ('Права и роли', {'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Служебные даты', {'fields': ('last_login', 'date_joined', 'created_at')}),
    )

    # набор полей на странице создания пользователя из админки
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'role', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
    )
