import importlib.util
import sys
from pathlib import Path


def import_module_from_path(module_name, file_path):
    """根据文件路径导入模块"""
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def read_file_lines(file_path, project_dir_name="mt5_bridge_server"):
    # 读取脚本行和路径
    file_lines_module = import_module_from_path("file_lines", file_path)
    if hasattr(file_lines_module, "file_lines"):
        def_file_lines = file_lines_module.file_lines
        lines, relative_path = def_file_lines()
        new_file_path = Path(__file__).parent.resolve() / project_dir_name / relative_path
        return lines, str(new_file_path)
    return None, None


def write_file(file_path, file_lines):
    # 写入文件
    if not Path(file_path).parent.is_dir():
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, mode="w", encoding="utf-8") as f:
        f.writelines(file_lines)


def generate_files(project_dir_name="mt5_bridge_server"):
    # 创建项目文件
    dir_path_file_lines = Path(__file__).resolve().parent / "file_lines_mt5_bridge_server"
    # print(f'File lines dir path: {str(dir_path_file_lines)}')
    for file_path_obj in dir_path_file_lines.iterdir():
        if file_path_obj.name.startswith("lines_"):
            current_lines, current_path = read_file_lines(
                file_path=str(file_path_obj), project_dir_name=project_dir_name
            )
            if current_lines is not None and current_path is not None:
                write_file(file_path=current_path, file_lines=current_lines)
    generated_project_dir_path = Path(__file__).resolve().parent / project_dir_name
    print(f"BridgeServer Files write success: {generated_project_dir_path!s}")


if __name__ == "__main__":
    # 创建服务端程序脚本 mt5_bridge_server
    # run: python dev_setup_project/bridge_server_setup.py
    project_dir_name = "mt5_bridge_server"
    generate_files(project_dir_name)
