from django.http import JsonResponse  # 导入 Json 响应工具
from .models import Product  # 导入 Product 模型

from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
import requests
import json
# 定义商品列表视图函数
def product_list(request):
    # 从数据库中获取所有商品
    products = Product.objects.all()

    # 用列表推导式格式化商品数据
    data = [
        {
            'id': product.id,
            'name': product.name,
            'price': float(product.price),  # 将 Decimal 转换为 float
            'image': request.build_absolute_uri(product.image.url) if product.image else ''  # 拼接完整图片地址
        }
        for product in products
    ]

    # 返回 JSON 响应
    return JsonResponse(data, safe=False)

# 从 django.http 模块中导入 JsonResponse 和 Http404
# JsonResponse 用于将 Python 字典转成 JSON 并返回给前端
# Http404 用于在找不到资源时返回 404 错误
from django.http import JsonResponse, Http404
# 从当前 app 的 models.py 中导入 Product 模型
# Product 是我们定义的商品数据模型，通常对应数据库中的一个表
from .models import Product

# 定义一个用于获取单个商品详情的视图函数
# 参数说明：
# - request：请求对象（用户发来的 HTTP 请求）
# - pk：商品的主键（primary key，主键，通常是商品的唯一 ID）
def product_detail(request, pk):
    try:
        # 尝试从数据库中根据主键 pk 查找商品对象
        # 如果找到，就赋值给变量 product
        product = Product.objects.get(pk=pk)

        # 构建一个 Python 字典，表示商品的详细信息
        data = {
            'id': product.id,  # 商品的ID
            'name': product.name,  # 商品名称
            'price': float(product.price),  # 商品价格，强制转换成 float 类型以确保 JSON 格式正确
            
            # 如果商品有图片，就生成图片的完整 URL（包括域名）
            # build_absolute_uri 会自动加上域名部分，比如 http://127.0.0.1:8000/media/xxx.jpg
            # 如果没有图片，就返回空字符串
            'image': request.build_absolute_uri(product.image.url) if product.image else '',

            # 如果 Product 模型中有 description 属性，则返回其值；否则返回空字符串
            # hasattr() 是用来检查某个对象是否有某个属性
            'description': product.description if hasattr(product, 'description') else ''
        }

        # 将商品信息以 JSON 格式返回给前端
        return JsonResponse(data)

    # 如果根据主键找不到商品，会抛出 Product.DoesNotExist 异常
    # 此时我们手动抛出一个 Http404 异常，告诉前端“商品不存在”
    except Product.DoesNotExist:
        raise Http404("商品不存在")


from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db import transaction
from .models import Product, Order, OrderItem

# 定义一个接口，只允许POST请求，用于创建订单
@api_view(['POST'])
# 使用事务原子操作，确保数据库操作要么全部成功，要么全部回滚
@transaction.atomic
def create_order(request):
    # 获取请求中提交的数据（JSON格式）
    data = request.data

    # 从数据中获取订单明细列表（商品项），默认空列表
    items = data.get('items', [])

    # 获取订单总金额
    total_amount = data.get('total_amount')

    # 创建一个订单记录，写入总金额，created_at会自动设置
    order = Order.objects.create(total_amount=total_amount)

    # 遍历订单中的每一个商品项，进行库存扣减和订单明细创建
    for item in items:
        product_id = item.get('product_id')  # 商品ID
        quantity = item.get('quantity')      # 购买数量
        price = item.get('price')            # 商品单价

        try:
            # 查询对应商品，select_for_update加锁，防止并发导致库存不准确
            product = Product.objects.select_for_update().get(id=product_id)
        except Product.DoesNotExist:
            # 如果商品不存在，设置事务回滚，返回错误响应
            transaction.set_rollback(True)
            return Response({'error': f'商品ID {product_id} 不存在'}, status=400)

        # 判断库存是否足够
        if product.stock < quantity:
            # 库存不足，回滚事务，返回错误
            transaction.set_rollback(True)
            return Response({'error': f'商品 "{product.name}" 库存不足'}, status=400)

        # 库存充足，扣减库存
        product.stock -= quantity
        product.save()  # 保存库存更新

        # 创建订单明细，关联订单和商品，写入数量和价格
        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=quantity,
            price=price
        )

    # 全部操作成功后，返回订单ID，表示下单成功
    return Response({'order_id': order.id})






import json
import requests
import logging
import traceback

from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import WechatUser

logger = logging.getLogger(__name__)

@csrf_exempt
def wechat_login(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'msg': '仅支持POST'})

    try:
        data = json.loads(request.body)
        code = data.get('code')
        if not code:
            return JsonResponse({'status': 'error', 'msg': '缺少 code'})

        url = (
            f"https://api.weixin.qq.com/sns/jscode2session?"
            f"appid={settings.WECHAT_APPID}&secret={settings.WECHAT_SECRET}"
            f"&js_code={code}&grant_type=authorization_code"
        )
        resp = requests.get(url)
        resp_data = resp.json()

        if 'openid' not in resp_data:
            return JsonResponse({'status': 'error', 'msg': '微信认证失败', 'debug': resp_data})

        openid = resp_data['openid']
        user, created = WechatUser.objects.get_or_create(openid=openid)

        return JsonResponse({
            'status': 'success',
            'user_id': user.id,
            'openid': user.openid,
            'nickname': user.nickname,
            'avatar_url': user.avatar_url,
            'points': user.points,
            'address': user.address,  # ✅ 添加地址字段
        })
    except Exception as e:
        import traceback
        traceback_str = traceback.format_exc()
        # 打印完整错误堆栈，方便调试
        print(traceback_str)
        if settings.DEBUG:
            return JsonResponse({'status': 'error', 'msg': '服务器内部错误', 'error': str(e)})
        else:
            return JsonResponse({'status': 'error', 'msg': '服务器内部错误'})




@csrf_exempt
def save_user_info(request):
    """
    保存微信用户昵称和头像接口
    """
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'msg': '仅支持POST'})

    try:
        data = json.loads(request.body)
        user_id = data.get('user_id')
        nickname = data.get('nickname')
        avatar_url = data.get('avatar_url')

        if not user_id:
            return JsonResponse({'status': 'error', 'msg': '缺少 user_id'})

        user = WechatUser.objects.get(id=user_id)
        user.nickname = nickname
        user.avatar_url = avatar_url
        user.save()

        return JsonResponse({'status': 'success'})

    except WechatUser.DoesNotExist:
        return JsonResponse({'status': 'error', 'msg': '用户不存在'})
    except Exception as e:
        if settings.DEBUG:
            return JsonResponse({'status': 'error', 'msg': str(e)})
        else:
            return JsonResponse({'status': 'error', 'msg': '服务器内部错误'})


from decimal import Decimal
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db import transaction

from decimal import Decimal
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db import transaction

@api_view(['POST'])
@transaction.atomic
def checkout(request):
    data = request.data
    user_id = data.get('user_id')
    items = data.get('items', [])

    # 转换总金额和总积分为Decimal
    try:
        total_price = Decimal(str(data.get('totalPrice', '0')))
        total_points = Decimal(str(data.get('totalPoints', '0')))
    except Exception:
        return Response({'error': '积分或金额格式错误'}, status=400)

    try:
        user = WechatUser.objects.select_for_update().get(id=user_id)
    except WechatUser.DoesNotExist:
        return Response({'error': '用户不存在'}, status=404)

    product_list = []
    total_points_needed = Decimal('0')
    for item in items:
        product_id = item.get('product_id')
        quantity = item.get('quantity', 1)

        try:
            product = Product.objects.select_for_update().get(id=product_id)
        except Product.DoesNotExist:
            return Response({'error': f'商品ID {product_id} 不存在'}, status=404)

        print(f"商品ID: {product_id}, 积分价: {product.points_price}, 数量: {quantity}")
        
        if product.stock < quantity:
            return Response({'error': f'商品 {product.name} 库存不足'}, status=400)

        total_points_needed += product.points_price * quantity
        product_list.append((product, quantity))

    if user.points < total_points_needed:
        return Response({'error': '积分不足'}, status=400)

    original_points = user.points  # 扣除前积分

    # # 扣除积分
    # user.points -= total_points_needed
    # user.save()

    print(f"用户积分扣减前: {user.points}")
    print(f"需要扣减积分: {total_points_needed}")
    user.points -= total_points_needed
    print(f"用户积分扣减后: {user.points}")
    user.save()


    # 刷新，确保数据库最新数据
    user.refresh_from_db()

    # 校验积分是否成功扣除
    if user.points != original_points - total_points_needed:
        transaction.set_rollback(True)  # 回滚事务
        return Response({'error': '积分扣除失败，请重试'}, status=500)

    # 积分扣除成功，执行后续订单创建和库存扣减
    order = Order.objects.create(
        user=user,
        total_amount=total_price,
        total_points=total_points_needed,
        is_paid=True
    )

    for product, quantity in product_list:
        product.stock -= quantity
        product.save()

        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=quantity,
            price=Decimal('0')  # 积分支付
        )

    return Response({'msg': '支付成功', 'order_id': order.id})




from django.http import JsonResponse
from .models import Order, OrderItem
@api_view(['POST'])
@transaction.atomic


def order_detail(request, order_id):
    BASE_URL = 'http://127.0.0.1:8000'  # 这里定义完整域名和端口

    try:
        order = Order.objects.get(id=order_id)
        items = OrderItem.objects.filter(order=order)

        item_list = []
        for item in items:
            product = item.product
            image_url = BASE_URL + product.image.url if product.image else ''
            item_list.append({
                'name': product.name,
                'image': image_url,      # 拼接完整 URL 返回给前端
                # 'price': float(item.price),
                'price': float(product.price),
                'quantity': item.quantity,
            })

        return JsonResponse({
            'status': 'success',
            'order_id': order.id,
            'total_amount': float(order.total_amount),
            'create_time': int(order.created_at.timestamp() * 1000),
            'items': item_list,
        })

    except Order.DoesNotExist:
        return JsonResponse({'status': 'error', 'error': '订单不存在'}, status=404)

    except Exception as e:
        import traceback
        print("订单详情接口异常：", traceback.format_exc())
        return JsonResponse({'status': 'error', 'error': str(e)}, status=500)



@csrf_exempt
def get_user_info(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'msg': '仅支持POST'})

    try:
        data = json.loads(request.body)
        openid = data.get('openid')
        if not openid:
            return JsonResponse({'status': 'error', 'msg': '缺少openid'})

        user = WechatUser.objects.get(openid=openid)

        return JsonResponse({
            'status': 'success',
            'user_id': user.id,
            'openid': user.openid,
            'nickname': user.nickname,
            'avatar_url': user.avatar_url,
            'points': float(user.points),  # Decimal 转 float
            'address': user.address,
        })
    except WechatUser.DoesNotExist:
        return JsonResponse({'status': 'error', 'msg': '用户不存在'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'msg': f'服务器错误: {str(e)}'})



from django.http import JsonResponse

def user_orders(request):
    openid = request.GET.get('openid')  # 或者 POST 获取，根据你前端请求调整

    try:
        user = WechatUser.objects.get(openid=openid)
    except WechatUser.DoesNotExist:
        return JsonResponse({'status': 'error', 'msg': '用户不存在'}, status=404)

    orders = Order.objects.filter(user=user).order_by('-created_at')

    orders_list = []
    for order in orders:
        orders_list.append({
            'order_id': order.id,
            'total_amount': float(order.total_amount),
            'total_points': float(order.total_points),
            'created_at': int(order.created_at.timestamp() * 1000),  # 时间戳毫秒
            'is_paid': order.is_paid,
        })

    return JsonResponse({'status': 'success', 'orders': orders_list})


from django.http import JsonResponse
from market.models import Product
from django.db.models import Q
from rest_framework.decorators import api_view
from django.db import transaction
import json

from django.http import JsonResponse
from market.models import Product
from django.db.models import Q
from rest_framework.decorators import api_view
from django.db import transaction
import json

@api_view(['POST'])
@transaction.atomic
def search_products(request):
    try:
        data = json.loads(request.body)
        query = data.get('q', '')
    except Exception:
        query = ''

    products = Product.objects.filter(
        Q(name__icontains=query) | Q(description__icontains=query)
    )

    # 这里设置你的服务器地址和端口（本地开发通常是127.0.0.1:8000）
    base_url = "http://127.0.0.1:8000"

    data = [
        {
            "id": p.id,
            "name": p.name,
            "price": float(p.price),
            "points_price": float(p.points_price),
            "stock": p.stock,
            "description": p.description,
            "image_url": base_url + p.image.url if p.image else "",
        } for p in products
    ]

    return JsonResponse(data, safe=False)





