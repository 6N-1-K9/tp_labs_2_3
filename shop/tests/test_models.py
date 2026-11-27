from django.test import TestCase
from shop.models import Product, Purchase, PromoCode
from datetime import datetime

class ProductTestCase(TestCase):
    def setUp(self):
        Product.objects.create(name="book", price="740")
        Product.objects.create(name="pencil", price="50")

    def test_correctness_types(self):
        self.assertIsInstance(Product.objects.get(name="book").name, str)
        self.assertIsInstance(Product.objects.get(name="book").price, int)
        self.assertIsInstance(Product.objects.get(name="pencil").name, str)
        self.assertIsInstance(Product.objects.get(name="pencil").price, int)

    def test_correctness_data(self):
        self.assertTrue(Product.objects.get(name="book").price == 740)
        self.assertTrue(Product.objects.get(name="pencil").price == 50)

    def test_str(self):
        self.assertEqual(str(Product.objects.get(name="book")), "book")


class PromoCodeTestCase(TestCase):
    """Вариант 1 «детские игрушки»: промокоды со скидкой 5/10/15%."""

    def setUp(self):
        self.product = Product.objects.create(name="toy", price=740)
        self.promo5 = PromoCode.objects.create(code="TOYS5", discount_percent=5)
        self.promo10 = PromoCode.objects.create(code="TOYS10", discount_percent=10)
        self.promo15 = PromoCode.objects.create(code="TOYS15", discount_percent=15)

    def test_discount_values_are_valid(self):
        """Тип промокода — только один из разрешённых размеров скидки."""
        for promo in PromoCode.objects.all():
            self.assertIn(promo.discount_percent, [5, 10, 15])

    def test_code_is_unique(self):
        with self.assertRaises(Exception):
            PromoCode.objects.create(code="TOYS5", discount_percent=10)

    def test_discounted_price_five_percent(self):
        self.assertEqual(self.promo5.discounted_price(self.product), 703)

    def test_discounted_price_ten_percent(self):
        self.assertEqual(self.promo10.discounted_price(self.product), 666)

    def test_discounted_price_fifteen_percent(self):
        self.assertEqual(self.promo15.discounted_price(self.product), 629)

    def test_str(self):
        self.assertEqual(str(self.promo5), "TOYS5 (-5%)")


class PurchaseTestCase(TestCase):
    def setUp(self):
        self.product_book = Product.objects.create(name="book", price="740")
        self.datetime = datetime.now()
        Purchase.objects.create(product=self.product_book,
                                person="Ivanov",
                                address="Svetlaya St.")

    def test_correctness_types(self):
        self.assertIsInstance(Purchase.objects.get(product=self.product_book).person, str)
        self.assertIsInstance(Purchase.objects.get(product=self.product_book).address, str)
        self.assertIsInstance(Purchase.objects.get(product=self.product_book).date, datetime)

    def test_correctness_data(self):
        self.assertTrue(Purchase.objects.get(product=self.product_book).person == "Ivanov")
        self.assertTrue(Purchase.objects.get(product=self.product_book).address == "Svetlaya St.")
        self.assertTrue(Purchase.objects.get(product=self.product_book).date.replace(microsecond=0) == \
            self.datetime.replace(microsecond=0))

    def test_purchase_without_promo_has_none(self):
        purchase = Purchase.objects.get(product=self.product_book)
        self.assertIsNone(purchase.promo)

    def test_purchase_stores_promo(self):
        promo = PromoCode.objects.create(code="TOYS10", discount_percent=10)
        purchase = Purchase.objects.create(product=self.product_book,
                                           person="Petrov",
                                           address="Dark St.",
                                           promo=promo)
        self.assertEqual(Purchase.objects.get(pk=purchase.pk).promo, promo)
