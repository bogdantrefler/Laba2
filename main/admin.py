from django.contrib import admin
from .models import Category, Product, Order, CartItem, Subscriber, Rating

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'created_at', 'updated_at')
    search_fields = ('name',)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'in_stock', 'created_at', 'updated_at')
    list_filter = ('category', 'in_stock')
    search_fields = ('name',)

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('customer_name', 'product', 'quantity', 'customer_phone', 'created_at', 'updated_at')
    search_fields = ('customer_name',)

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('product', 'quantity', 'session_key', 'created_at', 'updated_at')

@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'created_at', 'updated_at')
    search_fields = ('email', 'name')

@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ('name', 'product', 'score', 'created_at', 'updated_at')
    search_fields = ('name',)