from django import forms

from .models import PromoCode, Purchase


class PurchaseForm(forms.ModelForm):
    """Форма покупки с необязательным полем промокода."""

    promo_code = forms.CharField(
        max_length=50,
        required=False,
        label='Промокод',
        help_text='Необязательно: скидка 5, 10 или 15% в зависимости от типа промокода',
    )

    class Meta:
        model = Purchase
        fields = ['product', 'person', 'address']

    def clean_promo_code(self):
        code = self.cleaned_data['promo_code'].strip()
        if code and not PromoCode.objects.filter(code=code).exists():
            raise forms.ValidationError('Промокод не найден')
        return code
