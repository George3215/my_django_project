from django.db import models

# ===========================
# 商品模型：表示商城中的商品信息
# ===========================
class Product(models.Model):
    name = models.CharField('商品名称', max_length=100)  # 商品名称
    price = models.DecimalField('价格', max_digits=10, decimal_places=2)  # 商品价格（单位：元）
     
    points_price = models.DecimalField('积分价格', max_digits=10, decimal_places=2, default=0)# 在这里添加积分价格字段
    stock = models.IntegerField('库存数量')  # 商品库存数量
    description = models.TextField('商品描述', blank=True)  # 商品介绍，允许为空
    image = models.ImageField('商品图片', upload_to='products/', blank=True, null=True)  # 商品图片，可为空


    class Meta:
        verbose_name = '商品'
        verbose_name_plural = '商品'

    def __str__(self):
        return self.name




#用户模型
# 用户模型（用于小程序用户，含积分）
class WechatUser(models.Model):
    openid = models.CharField('微信用户唯一标识', max_length=50, unique=True)
    nickname = models.CharField(max_length=100, default="未知昵称")
    avatar_url = models.URLField('头像地址', blank=True, default='')
    points = models.DecimalField('用户积分', max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    address = models.CharField('收货地址', max_length=255, blank=True, default='')

    class Meta:
        verbose_name = '微信用户'
        verbose_name_plural = '微信用户'

    def __str__(self):
        return self.nickname or self.openid






# ===========================
# 用户模型：保存用户信息与可用积分
# ===========================
# 订单模型
class Order(models.Model):
    user = models.ForeignKey(WechatUser, on_delete=models.CASCADE, null=True, blank=True, verbose_name='用户')  # 使用 WechatUser
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    total_amount = models.DecimalField('总金额', max_digits=10, decimal_places=2)
    # total_points = models.IntegerField('积分金额', default=0)
    total_points = models.DecimalField('积分金额', max_digits=10, decimal_places=2, default=0)
    is_paid = models.BooleanField('是否已支付', default=False)

    class Meta:
        verbose_name = '订单'
        verbose_name_plural = '订单'

    def __str__(self):
        return f"订单#{self.id} - 用户: {self.user.nickname if self.user else '无用户'}"







# ===========================
# 订单项模型：订单中的每一个商品条目
# ===========================
class OrderItem(models.Model):
    order = models.ForeignKey(
        Order, 
        on_delete=models.CASCADE, 
        related_name='items', 
        verbose_name='所属订单'
    )
    product = models.ForeignKey(
        Product, 
        on_delete=models.PROTECT, 
        verbose_name='所属商品'
    )
    quantity = models.PositiveIntegerField('购买数量')
    price = models.DecimalField('单价（下单时）', max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = '订单项'
        verbose_name_plural = '订单项'

    def __str__(self):
        return f"{self.product.name} x {self.quantity}（￥{self.price}）"



