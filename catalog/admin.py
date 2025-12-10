from django.contrib import admin
from .models import Department, Category, Product, CatalogLog


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "stock", "is_active", "category", "department")
    list_filter = ("is_active", "category", "department")
    search_fields = ("name", "description")
    fields = ("name", "description", "price", "stock", "is_active", "category", "department", "image")


@admin.register(CatalogLog)
class CatalogLogAdmin(admin.ModelAdmin):
    list_display = ("product_name", "action", "staff_user", "created_at")
    list_filter = ("action", "created_at")
    search_fields = ("product_name", "staff_user__username")
    readonly_fields = ("created_at", "updated_at")
    ordering = ("-created_at",)
