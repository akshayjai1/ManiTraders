from urllib.parse import urlencode

from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .forms import EnquiryForm
from .models import BusinessCustomer, Category, Inventory, Product, Shop

def business_profile(request):
    if not request.user.is_authenticated:
        return None
    try:
        profile = request.user.business_profile
    except BusinessCustomer.DoesNotExist:
        return None
    return profile if profile.is_active else None

def visible_products():
    return Product.objects.filter(is_active=True, category__is_active=True).select_related("category").prefetch_related("images", "inventory__shop")

def index(request):
    return render(request, "catalog/index.html", {
        "categories": Category.objects.filter(is_active=True),
        "featured": visible_products().filter(featured=True)[:6],
        "shops": Shop.objects.filter(is_active=True),
    })

def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    products = visible_products().filter(category=category)
    search = request.GET.get("q", "").strip()
    if search:
        products = products.filter(name__icontains=search) | products.filter(sku__icontains=search)
    return render(request, "catalog/category.html", {"category": category, "products": products, "search": search})

def product_detail(request, slug):
    product = get_object_or_404(visible_products(), slug=slug)
    profile = business_profile(request)
    shops = Shop.objects.filter(is_active=True)
    inventory = Inventory.objects.filter(product=product, shop__is_active=True).select_related("shop")
    if not profile:
        inventory = inventory.none()
    via = request.GET.get("via", "")
    initial = {"customer_type": "business" if profile else "consumer"}
    if profile and profile.home_shop_id:
        initial["shop"] = profile.home_shop_id
    form = EnquiryForm(initial=initial)
    if request.method == "POST":
        form = EnquiryForm(request.POST)
        if form.is_valid():
            enquiry = form.save(commit=False)
            enquiry.product = product
            if via:
                enquiry.referred_by = get_object_or_404(BusinessCustomer, share_code=via, is_active=True)
            enquiry.save()
            message = (f"Enquiry {enquiry.reference}: {product.sku} - {product.name}; quantity {enquiry.quantity}; "
                       f"{enquiry.customer_name}; {enquiry.phone}")
            if enquiry.business_name:
                message += f"; business {enquiry.business_name}"
            if enquiry.note:
                message += f"; note: {enquiry.note}"
            message += f"; source: {enquiry.get_customer_type_display()}"
            if enquiry.referred_by:
                message += f" via {enquiry.referred_by.business_name}"
            whatsapp_url = "https://wa.me/" + enquiry.shop.whatsapp_number + "?" + urlencode({"text": message}) if enquiry.shop.whatsapp_number else ""
            request.session["last_enquiry"] = {"reference": enquiry.reference, "whatsapp_url": whatsapp_url}
            return redirect("catalog:enquiry_received")
    return render(request, "catalog/product.html", {
        "product": product, "shops": shops, "inventory": inventory, "business_profile": profile,
        "form": form, "via": via, "available_total": inventory.aggregate(total=Sum("quantity"))["total"] or 0,
    })

def shared_catalog(request, share_code):
    business = get_object_or_404(BusinessCustomer, share_code=share_code, is_active=True)
    return render(request, "catalog/shared.html", {
        "business": business, "categories": Category.objects.filter(is_active=True), "products": visible_products(),
    })

def enquiry_received(request):
    enquiry = request.session.pop("last_enquiry", None)
    if not enquiry:
        return redirect("catalog:index")
    return render(request, "catalog/enquiry_received.html", enquiry)

def offline(request):
    return render(request, "catalog/offline.html")

@login_required
def business_stock(request):
    profile = business_profile(request)
    if not profile:
        raise Http404
    stock = Inventory.objects.filter(shop__is_active=True, product__is_active=True).select_related("shop", "product", "product__category")
    return render(request, "catalog/business_stock.html", {"stock": stock, "profile": profile})
