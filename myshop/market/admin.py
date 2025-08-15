from django.contrib import admin
from .models import Product, WechatUser, Order, OrderItem


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'price', 'stock')
    search_fields = ('name',)


@admin.register(WechatUser)
class WechatUserAdmin(admin.ModelAdmin):  # 类名不能和模型名相同！
    list_display = ('openid', 'nickname', 'points')
    search_fields = ('openid', 'nickname')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total_amount', 'total_points', 'is_paid', 'created_at')
    search_fields = ('user__openid', 'user__nickname')


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'quantity', 'price')
    search_fields = ('product__name',)
