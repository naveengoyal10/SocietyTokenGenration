from django import forms
from .models import Family


class FamilyForm(forms.ModelForm):
    class Meta:
        model = Family
        fields = ['flat_number', 'family_name', 'contact_number', 'number_of_members', 'amount', 'payment_status']
        widgets = {name: forms.TextInput(attrs={'class': 'form-control'}) for name in ['flat_number', 'family_name', 'contact_number', 'number_of_members', 'amount']}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['payment_status'].widget.attrs['class'] = 'form-select'
