from django import forms
from .models import Portfolio

class BuyStockForm(forms.ModelForm):
    quantity = forms.DecimalField(
        min_value=1, 
        max_digits=10, 
        decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'})
    )
    
    class Meta:
        model = Portfolio
        fields = ['quantity']
        widgets = {
            'quantity': forms.NumberInput(attrs={'class': 'form-control'})
        }
