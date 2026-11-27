from django.shortcuts import render
from django.http import HttpResponse
from django.views.generic.edit import CreateView

from .forms import PurchaseForm
from .models import Product, Purchase, PromoCode


def index(request):
    products = Product.objects.all()
    context = {'products': products}
    return render(request, 'shop/index.html', context)


class PurchaseCreate(CreateView):
    model = Purchase
    form_class = PurchaseForm

    def form_valid(self, form):
        self.object = form.save(commit=False)
        code = form.cleaned_data['promo_code']
        if code:
            promo = PromoCode.objects.get(code=code)
            self.object.promo = promo
            price = promo.discounted_price(self.object.product)
            note = f' Скидка {promo.discount_percent}% по промокоду {promo.code}.'
        else:
            price = self.object.product.price
            note = ''
        self.object.save()
        return HttpResponse(f'Спасибо за покупку, {self.object.person}! '
                            f'К оплате: {price} руб.{note}')
