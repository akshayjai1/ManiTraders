from django.contrib import admin
from django.utils.html import format_html
from .models import BusinessCustomer, Category, Enquiry, Inventory, Product, ProductImage, Shop

admin.site.site_header = "Tile & Trade · Staff"
admin.site.site_title = "Tile & Trade Admin"
admin.site.index_title = "Catalog, inventory & enquiries"

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("sku", "name", "category", "is_active", "featured")
    list_filter = ("category", "is_active", "featured")
    search_fields = ("sku", "name", "description")
    prepopulated_fields = {"slug": ("sku", "name")}
    inlines = [ProductImageInline]

@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ("product", "shop", "quantity", "updated_at", "stock_note")
    list_filter = ("shop", "product__category")
    search_fields = ("product__sku", "product__name", "shop__name")
    autocomplete_fields = ("product", "shop")

@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ("reference", "created_at", "product", "quantity", "customer_name", "phone", "shop", "status")
    list_filter = ("status", "customer_type", "shop", "created_at")
    search_fields = ("reference", "customer_name", "business_name", "phone", "product__name", "product__sku")
    readonly_fields = ("reference", "created_at")
    autocomplete_fields = ("product", "shop", "referred_by")

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "sort_order", "is_active")
    list_editable = ("sort_order", "is_active")
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Shop)
class ShopAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "whatsapp_number", "is_active")
    list_editable = ("is_active",)
    search_fields = ("name", "address")
    prepopulated_fields = {"slug": ("name",)}

@admin.register(BusinessCustomer)
class BusinessCustomerAdmin(admin.ModelAdmin):
    list_display = ("business_name", "contact_name", "phone", "home_shop", "is_active", "share_link")
    search_fields = ("business_name", "contact_name", "phone", "user__username")
    autocomplete_fields = ("user", "home_shop")
    readonly_fields = ("share_code", "share_link")

    @admin.display(description="Share link")
    def share_link(self, obj):
        if not obj.pk:
            return "Save to generate"
        return format_html('<a href="/shared/{}/" target="_blank">/shared/{}/</a>', obj.share_code, obj.share_code)
