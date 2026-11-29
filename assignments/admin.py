from django.contrib import admin

# Register your models here.



from .models import Assignment


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):

    list_display = (
        "issue",
        "technician",
        "assigned_by",
        "assigned_at",
        "is_current",
    )

    list_filter = (
        "is_current",
        "assigned_at",
    )

    search_fields = (
        "issue__title",
        "technician__username",
        "assigned_by__username",
    )

    readonly_fields = ("assigned_at",)

    date_hierarchy = "assigned_at"
