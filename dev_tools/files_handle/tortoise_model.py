from decimal import Decimal

# from datetime import datetime, date


class TortoiseModel:
    """
    根据配置文件创建 tortoise 模型类
    from dev_tools.files_handle.tortoise_model import TortoiseModel    # 根据配置文件创建 tortoise 模型类
    #     self.cls_tortoise_model = TortoiseModel()        # 根据配置文件创建 tortoise 模型类
    """

    def __init__(self):

        # 字段类型映射表 (修正用户可能的拼写习惯 -> Tortoise 真实类名)
        self.type_mapping = {
            "IntegerField": "IntField",
            "StringField": "CharField",
            "file": "CharField",  # 文件通常存路径
        }
        self.column_props_processed_keys = {
            "pk",
            "null",
            "max_length",
            "description",
            "default",
            "unique",
            "index",
            "auto_now",
            "auto_now_add",
        }

    def generate_code_lines(self, configs):
        """
        Docstring for generate_code

        :param self: Description
        :param configs: [{"table_name": "customer",  "columns": [{'column_name': 'rowid', 'column_type': 'CharField'}, {'column_name': 'nick_name', 'column_type': 'CharField'}]}, ...]
        """
        lines = []
        lines.append("from tortoise import fields, models")
        lines.append("")

        for config in configs:
            table_name = config.get("table_name", "GeneratedModel")
            # 类名转大驼峰，例如 customer_order -> CustomerOrder
            class_name = "".join(word.capitalize() for word in table_name.split("_"))

            lines.append(f"class {class_name}(models.Model):")

            columns = config.get("columns", [])

            for col in columns:
                col_name = col.get("column_name")
                raw_type = col.get("column_type")

                # 1. 获取 Tortoise 对应的真实字段类型，如果没在映射表中，就用原名
                field_type = self.type_mapping.get(raw_type, raw_type)

                # 2. 构建参数列表
                params = self.generate_column_params(column_obj=col)

                # 3. 拼接单行代码
                # 格式: rowid = fields.CharField(max_length=255, description='...')
                param_str = ", ".join(params)
                lines.append(f"    {col_name} = fields.{field_type}({param_str})")

            # 添加 Meta 信息
            lines.append("")
            lines.append("    class Meta:")
            lines.append(f"        table = '{table_name}'")
            if config.get("table_description"):
                lines.append(f"        table_description = '{config.get('table_description')}'")

        return "\n".join(lines)

    def generate_column_params(self, column_obj):  # noqa: C901
        # 创建列的 参数
        # 1. 构建参数列表
        column_name = column_obj.get("column_name")
        field_type = column_obj.get("column_type")
        column_props = column_obj.get("column_props", {})
        params = []

        # --- 处理 PK (主键) ---
        # 如果配置里 explicitly 说它是 pk，或者名字叫 id/rowid (根据需求可选)
        if column_props.get("pk") is True:
            params.append("pk=True")

        # --- 处理 Null ---
        if column_props.get("null") is True:
            params.append("null=True")

        # Unique (唯一约束) -> 之前漏掉的
        if column_props.get("unique") is True:
            params.append("unique=True")

        # Index (索引) -> 之前漏掉的
        if column_props.get("index") is True:
            params.append("index=True")

        # 比如 DatetimeField 的自动时间
        if field_type in ["DatetimeField", "DateField"]:
            if column_props.get("auto_now"):
                params.append("auto_now=True")
            if column_props.get("auto_now_add"):
                params.append("auto_now_add=True")

        # 遍历剩余的所有 key
        for key, value in column_props.items():
            if key not in self.column_props_processed_keys and value is not None:
                # 只有当 value 不是 None 时才添加
                if isinstance(value, str):
                    params.append(f"{key}='{value}'")
                else:
                    params.append(f"{key}={value}")

        # 默认值
        default_params = self._update_field_default_params(column_name, field_type, column_props)
        params.extend(default_params)

        return params

    def _update_field_default_params(self, column_name, field_type, column_props):
        # 更新 CharField 的缺失参数 default description
        params = []
        if field_type == "CharField":
            max_len = column_props.get("max_length", 255)
            params.append(f"max_length={max_len}")

        # --- 处理 Description (核心需求) ---
        description = column_props.get("description", column_name)
        params.append(f"description='{description}'")

        # --- 处理 Default (核心需求) ---
        default_val = column_props.get("default", self._get_default_value_by_type(field_type))
        if default_val is not None:
            # 如果默认值是字符串，需要加引号；如果是数字或布尔值，直接放进去
            if isinstance(default_val, str):
                params.append(f"default='{default_val}'")
            else:
                params.append(f"default={default_val}")
        return params

    def _get_default_value_by_type(self, field_type: str):
        """
        根据 Tortoise ORM 的字段类型名称，返回对应的 Python 默认零值。
        支持标准名称 (IntField) 和常见别名 (IntegerField)。
        """
        # 1. 定义映射关系
        # key: 字段类型字符串, value: Python 对象
        defaults_map = {
            # --- 数字类型 ---
            "IntField": 0,
            "IntegerField": 0,  # 兼容别名
            "SmallIntField": 0,
            "BigIntField": 0,
            "FloatField": 0.0,
            "DecimalField": Decimal("0.00"),
            # --- 文本类型 ---
            "CharField": "",
            "StringField": "",  # 兼容别名
            "TextField": "",
            "UUIDField": None,  # UUID 通常由数据库或 uuid4 生成，默认给 None
            # --- 布尔类型 ---
            "BooleanField": False,
            # --- 集合/结构类型 ---
            "JSONField": {},  # 默认空字典
            "ArrayField": [],  # Postgres 数组
            # --- 二进制 ---
            "BinaryField": b"",
            # --- 时间类型 ---
            # 时间类型比较特殊，通常作为默认值是 None，
            # 或者在代码生成时使用 'functions.Now()'，这里返回 None 表示空
            "DatetimeField": None,
            "DateField": None,
            "TimeField": None,
        }

        # 2. 查找并返回 (如果找不到，默认返回 None)
        return defaults_map.get(field_type)


if __name__ == "__main__":
    # 测试脚本
    from pathlib import Path

    dev_setup_project_path = Path(__file__).resolve().parent.parent
