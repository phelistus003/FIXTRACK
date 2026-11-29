from django.contrib import admin

# Register your models here.



from .models import IssueReport


@admin.register(IssueReport)
class IssueReportAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "asset",
        "reporter",
        "severity",
        "status",
        "created_at",
        "last_action_at",
    )

    list_filter = (
        "status",
        "severity",
        "asset__department",
    )

    search_fields = (
        "title",
        "description",
        "asset__name",
        "asset__asset_number",
        "reporter__username",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
        "last_action_at",
    )

    date_hierarchy = "created_at"
