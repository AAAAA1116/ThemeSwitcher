#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
打包脚本 - 将程序打包成exe
支持两种打包方式：
1. 使用 spec 文件（推荐，更灵活）
2. 使用命令行参数（备用）
"""

import PyInstaller.__main__
import os
import sys
import shutil

# 获取当前目录
current_dir = os.path.dirname(os.path.abspath(__file__))
script_path = os.path.join(current_dir, "theme_switcher.py")
spec_path = os.path.join(current_dir, "ThemeSwitcher.spec")
icon_path = None  # 如果有图标文件，可以在这里指定

def build_with_spec(dist_dir="dist"):
    """使用 spec 文件打包（推荐方式）"""
    print("=" * 50)
    print("使用 spec 文件打包...")
    print("=" * 50)
    
    if not os.path.exists(spec_path):
        print(f"错误：找不到 spec 文件: {spec_path}")
        return False
    
    args = [
        spec_path,
        "--clean",     # 清理临时文件
        "--noconfirm", # 覆盖输出文件时不询问
        f"--distpath={dist_dir}",  # 指定输出目录
    ]
    
    try:
        PyInstaller.__main__.run(args)
        print("\n✓ 打包完成！")
        return True
    except Exception as e:
        print(f"\n✗ 打包失败: {e}")
        return False

def build_with_args(dist_dir="dist"):
    """使用命令行参数打包（备用方式）"""
    print("=" * 50)
    print("使用命令行参数打包...")
    print("=" * 50)
    
    args = [
        script_path,
        "--name=ThemeSwitcher",
        "--onefile",  # 打包成单个exe文件
        "--windowed",  # 不显示控制台窗口
        "--clean",     # 清理临时文件
        "--noconfirm", # 覆盖输出文件时不询问
        f"--distpath={dist_dir}",  # 指定输出目录
    ]
    
    # 如果有图标，添加图标参数
    if icon_path and os.path.exists(icon_path):
        args.append(f"--icon={icon_path}")
    
    try:
        PyInstaller.__main__.run(args)
        print("\n✓ 打包完成！")
        return True
    except Exception as e:
        print(f"\n✗ 打包失败: {e}")
        return False

def main():
    """主函数"""
    print("\n" + "=" * 50)
    print("Windows主题自动切换工具 - 打包脚本")
    print("=" * 50 + "\n")
    
    # 检查依赖
    try:
        import PyInstaller
        print(f"✓ PyInstaller 版本: {PyInstaller.__version__}")
    except ImportError:
        print("✗ 错误：未安装 PyInstaller")
        print("请运行: pip install pyinstaller")
        sys.exit(1)
    
    # 检查主程序文件
    if not os.path.exists(script_path):
        print(f"✗ 错误：找不到主程序文件: {script_path}")
        sys.exit(1)
    print(f"✓ 主程序文件: {script_path}")
    
    # 指定输出目录为 dist2
    dist_dir = "dist2"
    print(f"✓ 输出目录: {dist_dir}")
    
    # 优先使用 spec 文件打包
    if os.path.exists(spec_path):
        success = build_with_spec(dist_dir)
    else:
        print(f"⚠ 未找到 spec 文件，使用命令行参数打包...")
        success = build_with_args(dist_dir)
    
    if success:
        exe_path = os.path.join(current_dir, dist_dir, 'ThemeSwitcher.exe')
        if os.path.exists(exe_path):
            file_size = os.path.getsize(exe_path) / (1024 * 1024)  # MB
            print(f"\n✓ exe文件位置: {exe_path}")
            print(f"✓ 文件大小: {file_size:.2f} MB")
            print("\n" + "=" * 50)
            print(f"打包成功！可以运行 {dist_dir}/ThemeSwitcher.exe 进行测试")
            print("=" * 50)
        else:
            print(f"\n⚠ 警告：未找到生成的exe文件: {exe_path}")
    else:
        print("\n" + "=" * 50)
        print("打包失败，请检查错误信息")
        print("=" * 50)
        sys.exit(1)

if __name__ == "__main__":
    main()

