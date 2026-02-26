from django.contrib import admin

from .models import User
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin


class UserAdmin(admin.ModelAdmin):

    def delete_queryset(self, request, queryset):
        """Given a queryset, delete it from the database."""
        for item in queryset:
            item.delete()

    def get_list_display(self, request):
        return self.list_display + ('is_deleted', 'is_active')

    @admin.display(boolean=True)
    def is_deleted(self, obj):
        return True if obj.deleted_at else False

    @admin.display(boolean=True)
    def is_active(self, obj):
        return obj.is_active

    def get_readonly_fields(self, request, obj=None):
        return self.readonly_fields + ('updated_by', 'created_by', 'deleted_at', 'updated_at', 'created_at')


admin.site.register(User, UserAdmin)
