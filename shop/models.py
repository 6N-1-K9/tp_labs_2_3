from django.db import models


class PromoCode(models.Model):
    """Промокод магазина детских игрушек.

    Тип промокода задаёт размер скидки на любой товар: 5, 10 или 15%.
    """
    code = models.CharField(max_length=50, unique=True)
    discount_percent = models.PositiveSmallIntegerField(
        choices=[(5, '5%'), (10, '10%'), (15, '15%')],
    )

    def discounted_price(self, product):
        """Цена товара с учётом скидки промокода (целочисленный расчёт)."""
        return product.price * (100 - self.discount_percent) // 100

    def __str__(self):
        return f'{self.code} (-{self.discount_percent}%)'


class Product(models.Model):
    name = models.CharField(max_length=200)
    price = models.PositiveIntegerField()

    def __str__(self):
        return self.name


class Purchase(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    person = models.CharField(max_length=200)
    address = models.CharField(max_length=200)
    date = models.DateTimeField(auto_now_add=True)
    promo = models.ForeignKey(
        PromoCode, null=True, blank=True, on_delete=models.SET_NULL,
    )
