from django.contrib import admin

# Register your models here.


from .models import Department, Category, Asset


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "location")
    search_fields = ("name", "location")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "asset_number",
        "category",
        "department",
        "status",
    )

    list_filter = ("status", "category", "department")

    search_fields = (
        "name",
        "asset_number",
        "department__name",
    )
