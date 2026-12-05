import secrets
from django.conf import settings
from django.core.validators import MinValueValidator
from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse
from django.utils.text import slugify

def new_share_code():
    return secrets.token_urlsafe(12)

class Shop(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True, blank=True)
    address = models.TextField(blank=True)
    whatsapp_number = models.CharField(max_length=20, blank=True, help_text="Country code plus digits, e.g. 919876543210")
    is_active = models.BooleanField(default=True)
    class Meta: ordering = ["name"]
    def save(self, *args, **kwargs):
        if not self.slug: self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    def __str__(self): return self.name

class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True)
    description = models.CharField(max_length=240, blank=True)
    icon = models.CharField(max_length=8, default="◈", help_text="A short symbol or emoji")
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    class Meta: ordering = ["sort_order", "name"]; verbose_name_plural = "categories"
    def save(self, *args, **kwargs):
        if not self.slug: self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    def __str__(self): return self.name

class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    sku = models.CharField(max_length=60, unique=True)
    name = models.CharField(max_length=180)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)
    dimensions = models.CharField(max_length=80, blank=True)
    finish = models.CharField(max_length=80, blank=True)
    is_active = models.BooleanField(default=True)
    featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["name"]
    def save(self, *args, **kwargs):
        if not self.slug: self.slug = slugify(f"{self.sku}-{self.name}")
        super().save(*args, **kwargs)
    def get_absolute_url(self): return reverse("catalog:product_detail", kwargs={"slug": self.slug})
    def __str__(self): return f"{self.sku} · {self.name}"

class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.FileField(upload_to="products/%Y/%m/", validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])])
    alt_text = models.CharField(max_length=160, blank=True)
    caption = models.CharField(max_length=160, blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    class Meta: ordering = ["sort_order", "id"]
    def __str__(self): return self.caption or self.alt_text or self.product.name

class Inventory(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="inventory")
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name="inventory")
    quantity = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)
    stock_note = models.CharField(max_length=160, blank=True)
    class Meta:
        ordering = ["shop__name", "product__name"]
        constraints = [models.UniqueConstraint(fields=["product", "shop"], name="unique_product_stock_per_shop")]
    def __str__(self): return f"{self.product.sku} · {self.shop.name}: {self.quantity}"

class BusinessCustomer(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="business_profile")
    business_name = models.CharField(max_length=160)
    contact_name = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    home_shop = models.ForeignKey(Shop, on_delete=models.SET_NULL, null=True, blank=True, related_name="business_customers")
    share_code = models.CharField(max_length=24, unique=True, default=new_share_code)
    is_active = models.BooleanField(default=True)
    class Meta: ordering = ["business_name"]
    def __str__(self): return self.business_name

class Enquiry(models.Model):
    class CustomerType(models.TextChoices):
        BUSINESS = "business", "Business customer"
        CONSUMER = "consumer", "Retail customer"
    class Status(models.TextChoices):
        NEW = "new", "New"
        CONTACTED = "contacted", "Contacted"
        QUOTED = "quoted", "Quoted"
        CLOSED = "closed", "Closed"
    reference = models.CharField(max_length=12, unique=True, editable=False)
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="enquiries")
    shop = models.ForeignKey(Shop, on_delete=models.PROTECT, related_name="enquiries")
    customer_type = models.CharField(max_length=12, choices=CustomerType.choices)
    customer_name = models.CharField(max_length=120)
    business_name = models.CharField(max_length=160, blank=True)
    phone = models.CharField(max_length=20)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    note = models.TextField(blank=True)
    referred_by = models.ForeignKey(BusinessCustomer, on_delete=models.SET_NULL, null=True, blank=True, related_name="enquiries")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.NEW)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["-created_at"]
    def save(self, *args, **kwargs):
        if not self.reference: self.reference = secrets.token_hex(6).upper()
        super().save(*args, **kwargs)
    def __str__(self): return f"{self.reference} · {self.product.name} × {self.quantity}"
