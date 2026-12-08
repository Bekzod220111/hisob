from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class FamilyUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Family", {"fields": ("family_name",)}),)
