# 数据库配置文件. 用于生成tortoise model等文件


def models_list():
    # 数据表配置
    # from dev_setup_project.dev_configs.configs_db import models_list

    return [
        {
            "prefix": "assist_adminer",
            "table_name": "customer",
            "explains": "用户表",
            "methods": [
                "customer_get",
                "customer_get_foreign_rowids",
                "customer_get_foreign_tables",
                "customer_post_foreign_tables",
                "customer_post",
                "customer_post_multiple",
                "customer_update",
                "customer_update_multiple",
                "customer_delete",
                "customer_del_multiple",
            ],
            "columns": [
                # id 自动生成
                {
                    "column_name": "rowid",
                    "column_type": "CharField",
                    "column_props": {"description": "行数据id(nanoid生成唯一,每张表都有)", "max_length": 64},
                },
                {
                    "column_name": "nick_name",
                    "column_type": "CharField",
                    "column_props": {"description": "昵称", "max_length": 128},
                },
                {
                    "column_name": "open_id",
                    "column_type": "CharField",
                    "column_props": {"description": "用户Alipay等open_id", "max_length": 128},
                },
                {
                    "column_name": "taobao_id",
                    "column_type": "CharField",
                    "column_props": {"description": "用户淘宝id", "max_length": 128},
                },
                {
                    "column_name": "avatar",
                    "column_type": "CharField",
                    "column_props": {"description": "头像url", "default": ""},
                },
                {
                    "column_name": "platform_name",
                    "column_type": "CharField",
                    "column_props": {"description": "销售平台名称", "max_length": 128},
                },
                {
                    "column_name": "status",
                    "column_type": "IntegerField",
                    "column_props": {"description": "顾客状态:0-无效,1-有效", "default": 1},
                },
                {
                    "column_name": "phone",
                    "column_type": "CharField",
                    "column_props": {"description": "顾客电话", "max_length": 128},
                },
                {
                    "column_name": "json_category_ids",
                    "column_type": "CharField",
                    "column_props": {
                        "description": "categories表ids, 顾客分类, vip, normal, block(黑明单)",
                        "default": "[]",
                        "blank": True,
                        "max_length": 255,
                    },
                },
                {
                    "column_name": "json_rowid_categories",
                    "column_type": "CharField",
                    "column_props": {
                        "description": "categories表rowid, 顾客分类, vip, normal, block(黑明单)",
                        "default": "[]",
                        "blank": True,
                        "max_length": 255,
                    },
                },
                {
                    "column_name": "timestamp_add",
                    "column_type": "IntegerField",
                    "column_props": {"description": "创建时间戳", "default": "int(time.time())"},
                },
                {
                    "column_name": "timestamp_update",
                    "column_type": "IntegerField",
                    "column_props": {"description": "最后更新时间戳", "default": "int(time.time())"},
                },
                {
                    "column_name": "explains",
                    "column_type": "CharField",
                    "column_props": {"description": "说明", "default": ""},
                },
            ],
            "str_column": "nick_name",  # def __str__(self): return <str_column>
            "tbk_sdk_class": "",  # 对应的淘宝客sdk类名称
            "columns_cos": [],  # 腾讯云对象存储cos name 列
            "columns_oss": [],  # 阿里云对象存储oss name 列(ossname_ 开头)
            "columns_amount": [],  # 金额列 amounts_ 开头
            "columns_timestamp": [],  # 时间戳列 timestamp_ 开头
            "post_update_columns": [],  # 新增和修改的列(id 不列出)
            "columns_json": [],  # 列 json 字符串 (json_ 开头)
            "query_columns": [
                "nick_name",
            ],  # 查询的列
        },
    ]
