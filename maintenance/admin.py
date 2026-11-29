
# Register your models here.

from django.contrib import admin

from .models import MaintenanceActivity, Resolution


@admin.register(MaintenanceActivity)
class MaintenanceActivityAdmin(admin.ModelAdmin):

    list_display = (
        "issue",
        "technician",
        "created_at",
    )

    search_fields = (
        "issue__title",
        "technician__username",
        "action_taken",
    )

    readonly_fields = ("created_at",)

    date_hierarchy = "created_at"


@admin.register(Resolution)
class ResolutionAdmin(admin.ModelAdmin):

    list_display = (
        "issue",
        "resolved_by",
        "resolved_at",
    )

    search_fields = (
        "issue__title",
        "resolved_by__username",
        "summary",
    )

    readonly_fields = ("resolved_at",)

    date_hierarchy = "resolved_at"

