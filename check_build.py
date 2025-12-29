#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
打包前检查脚本 - 验证项目是否准备好打包
"""

import os
import sys

def check_file_exists(filepath, description):
    """检查文件是否存在"""
    exists = os.path.exists(filepath)
    status = "✓" if exists else "✗"
    print(f"{status} {description}: {filepath}")
    return exists

def check_dependencies():
    """检查依赖是否安装"""
    try:
        import PyInstaller
        print(f"✓ PyInstaller 已安装: {PyInstaller.__version__}")
        return True
    except ImportError:
        print("✗ PyInstaller 未安装")
        print("  请运行: pip install pyinstaller")
        return False

def check_python_version():
    """检查Python版本"""
    version = sys.version_info
    if version.major == 3 and version.minor >= 7:
        print(f"✓ Python 版本: {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"✗ Python 版本过低: {version.major}.{version.minor}.{version.micro}")
        print("  需要 Python 3.7 或更高版本")
        return False

def main():
    """主检查函数"""
    print("=" * 60)
    print("项目打包准备检查")
    print("=" * 60 + "\n")
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 检查必需文件
    print("【必需文件检查】")
    files_to_check = [
        ("theme_switcher.py", "主程序文件"),
        ("build_exe.py", "打包脚本"),
        ("ThemeSwitcher.spec", "PyInstaller配置文件"),
        ("requirements.txt", "依赖文件"),
    ]
    
    all_files_exist = True
    for filename, description in files_to_check:
        filepath = os.path.join(current_dir, filename)
        if not check_file_exists(filepath, description):
            all_files_exist = False
    
    print("\n【环境检查】")
    python_ok = check_python_version()
    pyinstaller_ok = check_dependencies()
    
    print("\n【项目结构检查】")
    dist_dir = os.path.join(current_dir, "dist")
    build_dir = os.path.join(current_dir, "build")
    
    if os.path.exists(dist_dir):
        print(f"✓ dist 目录存在: {dist_dir}")
        exe_file = os.path.join(dist_dir, "ThemeSwitcher.exe")
        if os.path.exists(exe_file):
            size = os.path.getsize(exe_file) / (1024 * 1024)
            print(f"  → 已有打包文件: ThemeSwitcher.exe ({size:.2f} MB)")
    else:
        print(f"ℹ dist 目录不存在（打包时会自动创建）")
    
    if os.path.exists(build_dir):
        print(f"ℹ build 目录存在: {build_dir}（打包临时文件）")
    
    print("\n" + "=" * 60)
    if all_files_exist and python_ok and pyinstaller_ok:
        print("✓ 所有检查通过！可以开始打包")
        print("\n运行打包命令:")
        print("  python build_exe.py")
        return 0
    else:
        print("✗ 检查未通过，请修复上述问题后重试")
        return 1

if __name__ == "__main__":
    sys.exit(main())

