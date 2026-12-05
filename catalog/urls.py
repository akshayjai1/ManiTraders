from django.urls import path
from . import views

app_name = "catalog"
urlpatterns = [
    path("", views.index, name="index"),
    path("categories/<slug:slug>/", views.category_detail, name="category"),
    path("products/<slug:slug>/", views.product_detail, name="product_detail"),
    path("shared/<str:share_code>/", views.shared_catalog, name="shared"),
    path("my-stock/", views.business_stock, name="business_stock"),
    path("enquiry-received/", views.enquiry_received, name="enquiry_received"),
    path("offline/", views.offline, name="offline"),
]
