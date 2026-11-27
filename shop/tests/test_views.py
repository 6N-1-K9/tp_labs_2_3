from django.test import TestCase, Client

from shop.models import Product, PromoCode, Purchase
from shop.views import PurchaseCreate

class PurchaseCreateTestCase(TestCase):
    def setUp(self):
        self.client = Client()

    def test_webpage_accessibility(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)


class PurchaseWithPromoTestCase(TestCase):
    """Вариант 1 «детские игрушки»: покупка с промокодом и без."""

    def setUp(self):
        self.client = Client()
        self.product = Product.objects.create(name="toy", price=1000)
        PromoCode.objects.create(code="TOYS10", discount_percent=10)

    def _post_purchase(self, promo_code=''):
        return self.client.post(f'/buy/{self.product.id}/', {
            'product': str(self.product.id),
            'person': 'Ivanov',
            'address': 'Svetlaya St.',
            'promo_code': promo_code,
        })

    def test_purchase_without_promo_shows_full_price(self):
        response = self._post_purchase()
        self.assertEqual(response.status_code, 200)
        self.assertIn('К оплате: 1000 руб.', response.content.decode())
        purchase = Purchase.objects.get(person='Ivanov')
        self.assertIsNone(purchase.promo)

    def test_purchase_with_valid_promo_shows_discounted_price(self):
        response = self._post_purchase('TOYS10')
        self.assertEqual(response.status_code, 200)
        self.assertIn('К оплате: 900 руб.', response.content.decode())
        self.assertIn('Скидка 10% по промокоду TOYS10', response.content.decode())
        purchase = Purchase.objects.get(person='Ivanov')
        self.assertEqual(purchase.promo.code, 'TOYS10')

    def test_purchase_with_unknown_promo_shows_error(self):
        response = self._post_purchase('NOPE')
        self.assertEqual(response.status_code, 200)
        self.assertIn('Промокод не найден', response.content.decode())
        self.assertNotIn('Спасибо за покупку', response.content.decode())
        self.assertEqual(Purchase.objects.count(), 0)

    def test_purchase_with_blank_promo_is_allowed(self):
        response = self._post_purchase('   ')
        self.assertEqual(response.status_code, 200)
        self.assertIn('К оплате: 1000 руб.', response.content.decode())
