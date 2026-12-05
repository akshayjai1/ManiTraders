from django import forms
from .models import Enquiry, Shop

class EnquiryForm(forms.ModelForm):
    class Meta:
        model = Enquiry
        fields = ("customer_type", "customer_name", "business_name", "phone", "shop", "quantity", "note")
        widgets = {
            "customer_type": forms.RadioSelect,
            "customer_name": forms.TextInput(attrs={"placeholder": "Your name", "autocomplete": "name"}),
            "business_name": forms.TextInput(attrs={"placeholder": "Business name (if applicable)"}),
            "phone": forms.TextInput(attrs={"placeholder": "+91", "inputmode": "tel", "autocomplete": "tel"}),
            "quantity": forms.NumberInput(attrs={"min": "1", "value": "1"}),
            "note": forms.Textarea(attrs={"rows": 3, "placeholder": "Any details for the shop?"}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["shop"].queryset = Shop.objects.filter(is_active=True)
        self.fields["shop"].empty_label = "Choose a shop"
