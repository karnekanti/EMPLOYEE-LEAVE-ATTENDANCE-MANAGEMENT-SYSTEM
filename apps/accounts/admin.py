from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'username', 'role', 'department', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Employee details', {'fields': ('role', 'department', 'profile_picture')}),
    )
    add_fieldsets = (
        (
            None,
            {
                'classes': ('wide',),
                'fields': ('email', 'username', 'password1', 'password2', 'role', 'department'),
            },
        ),
    )
