import test_base

from dev_setup_project.dev_configs.configs_db import models_list
from dev_tools.files_handle.tortoise_model import TortoiseModel  # 根据配置文件创建 tortoise 模型类

#     self.cls_tortoise_model = TortoiseModel()        # 根据配置文件创建 tortoise 模型类

if __name__ == "__main__":
    # run: python dev_setup_project/tests/test_tortiose_model.py
    cls_tortoise_model = TortoiseModel()  # 根据配置文件创建 tortoise 模型类

    lines = cls_tortoise_model.generate_code_lines(configs=models_list())
    result_path = test_base.test_results_dir_path / "tortoise_modles.py"

    with open(file=str(result_path), mode="w", encoding="utf-8") as f:
        f.writelines(lines)
