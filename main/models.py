from django.db import models
from django.contrib.auth.models import User
import random
import string
from django.utils import timezone

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name='Назва категорії')
    description = models.TextField(verbose_name='Опис', blank=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Створено о')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Оновлено о')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Категорія'
        verbose_name_plural = 'Категорії'


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name='Категорія')
    name = models.CharField(max_length=200, verbose_name='Назва товару')
    description = models.TextField(verbose_name='Опис', blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Ціна (грн)')
    image = models.ImageField(upload_to='products/', verbose_name='Фото', blank=True, null=True)
    in_stock = models.BooleanField(default=True, verbose_name='В наявності')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Створено о')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Оновлено о')

    def __str__(self):
        return self.name

    def average_rating(self):
        ratings = self.ratings.all()
        if ratings.exists():
            return round(sum(r.score for r in ratings) / ratings.count(), 1)
        return None

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товари'


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Користувач')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Товар')
    customer_name = models.CharField(max_length=200, verbose_name='Ім\'я покупця')
    customer_phone = models.CharField(max_length=20, verbose_name='Телефон')
    quantity = models.PositiveIntegerField(default=1, verbose_name='Кількість')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Створено о')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Оновлено о')

    def __str__(self):
        return f'{self.customer_name} - {self.product.name}'

    class Meta:
        verbose_name = 'Замовлення'
        verbose_name_plural = 'Замовлення'


class CartItem(models.Model):
    session_key = models.CharField(max_length=100, verbose_name='Сесія')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Товар')
    quantity = models.PositiveIntegerField(default=1, verbose_name='Кількість')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Створено о')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Оновлено о')

    def total_price(self):
        return self.product.price * self.quantity

    def __str__(self):
        return f'{self.product.name} x{self.quantity}'

    class Meta:
        verbose_name = 'Кошик'
        verbose_name_plural = 'Кошик'


class Subscriber(models.Model):
    name = models.CharField(max_length=200, verbose_name='Ім\'я')
    email = models.EmailField(unique=True, verbose_name='Email')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Створено о')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Оновлено о')

    def __str__(self):
        return self.email

    class Meta:
        verbose_name = 'Підписник'
        verbose_name_plural = 'Підписники'


class Rating(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='ratings', verbose_name='Товар')
    name = models.CharField(max_length=200, verbose_name='Ім\'я')
    score = models.PositiveIntegerField(verbose_name='Оцінка (1-5)')
    comment = models.TextField(verbose_name='Коментар', blank=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Створено о')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Оновлено о')

    def __str__(self):
        return f'{self.name} — {self.product.name} ({self.score}/5)'

    class Meta:
        verbose_name = 'Оцінка'
        verbose_name_plural = 'Оцінки'


class PasswordResetCode(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Користувач')
    code = models.CharField(max_length=6, verbose_name='Код')
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(verbose_name='Дійсний до')

    def is_valid(self):
        return timezone.now() < self.expires_at

    def __str__(self):
        return f'{self.user.username} — {self.code}'

    class Meta:
        verbose_name = 'Код відновлення'
        verbose_name_plural = 'Коди відновлення'