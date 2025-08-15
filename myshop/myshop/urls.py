from django.contrib import admin
from django.urls import path,include
from market.views import product_list  # ✅ 正确导入视图函数


# 以下两行用于支持开发时访问图片文件
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),        # 后台路径
    path('market/', include('market.urls')),  # 必须挂载 market 的路由
]

# 如果是调试模式，添加图片路径处理
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)