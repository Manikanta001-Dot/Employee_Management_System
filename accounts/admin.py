from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ('employee_id', 'username', 'email', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Employee Info', {'fields': ('employee_id',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Employee Info', {'fields': ('employee_id',)}),
    )
