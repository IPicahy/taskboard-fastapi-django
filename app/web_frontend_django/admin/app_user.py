from django.contrib import admin
from web_frontend_django.models import AppUser

@admin.register(AppUser)
class UserAdmin(admin.ModelAdmin):
    list_display = ('login', 'first_name', 'last_name', 'role', 'email', 'department')
    list_filter = ('role', 'department')
    search_fields = ('login', 'first_name', 'last_name', 'email')
