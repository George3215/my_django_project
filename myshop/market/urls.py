from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from . import views
from .views import create_order
from . import views
urlpatterns = [
    path('product/', views.product_list),  # 商品详情页
    path('product/<int:pk>/', views.product_detail),  # 商品详情
    path('orders/create/', create_order, name='create_order'),#订单详情
    path('wechat_login/', views.wechat_login, name='wechat_login'),# 小程序登录接口
    path('save_user_info/', views.save_user_info, name='save_user_info'),
    path('checkout/', views.checkout, name='checkout'),
    path('orders_details/<int:order_id>/', views.order_detail),  # ✅ 添加这一行
    path('user_info/', views.get_user_info),
    path('user_orders/', views.user_orders, name='user_orders'),
    path('search_products/', views.search_products, name='search_products'),
    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


