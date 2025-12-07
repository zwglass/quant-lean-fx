from tortoise import fields, models


class Customer(models.Model):
    rowid = fields.CharField(max_length=64, description="行数据id(nanoid生成唯一,每张表都有)", default="")
    nick_name = fields.CharField(max_length=128, description="昵称", default="")
    open_id = fields.CharField(max_length=128, description="用户Alipay等open_id", default="")
    taobao_id = fields.CharField(max_length=128, description="用户淘宝id", default="")
    avatar = fields.CharField(max_length=255, description="头像url", default="")
    platform_name = fields.CharField(max_length=128, description="销售平台名称", default="")
    status = fields.IntField(description="顾客状态:0-无效,1-有效", default=1)
    phone = fields.CharField(max_length=128, description="顾客电话", default="")
    json_category_ids = fields.CharField(
        blank=True, max_length=255, description="categories表ids, 顾客分类, vip, normal, block(黑明单)", default="[]"
    )
    json_rowid_categories = fields.CharField(
        blank=True, max_length=255, description="categories表rowid, 顾客分类, vip, normal, block(黑明单)", default="[]"
    )
    timestamp_add = fields.IntField(description="创建时间戳", default="int(time.time())")
    timestamp_update = fields.IntField(description="最后更新时间戳", default="int(time.time())")
    explains = fields.CharField(max_length=255, description="说明", default="")

    class Meta:
        table = "customer"
