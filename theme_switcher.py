#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Windows主题自动切换工具 - GUI版本
"""

import os
import sys
import threading
import subprocess
import json
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import winreg
import ctypes
from ctypes import wintypes


class ThemeSwitcher:
    def __init__(self, root):
        self.root = root
        self._tray_icon = None
        self.root.title("Windows主题自动切换工具")
        self.root.geometry("500x520")
        self.root.resizable(False, False)
        
        # 获取程序所在目录
        if getattr(sys, 'frozen', False):
            self.app_dir = os.path.dirname(sys.executable)
        else:
            self.app_dir = os.path.dirname(os.path.abspath(__file__))
        
        self.config_file = os.path.join(self.app_dir, "config.json")
        self.dark_reg_file = os.path.join(self.app_dir, "EnableDarkMode.reg")
        self.light_reg_file = os.path.join(self.app_dir, "EnableLightMode.reg")
        self.dark_bat_file = os.path.join(self.app_dir, "EnableDarkMode.bat")
        self.light_bat_file = os.path.join(self.app_dir, "EnableLightMode.bat")
        self.check_bat_file = os.path.join(self.app_dir, "CheckAndApplyTheme.bat")
        
        # 加载配置
        self.config = self.load_config()
        
        # 创建界面
        self.create_widgets()
        
        # 初始化注册表文件和批处理文件
        self.init_files()
        
        # 如果启用了"设定时间后登入仍然修改"，检查并切换主题
        if self.config.get("apply_after_login", True):
            self.check_and_apply_theme()

        self._init_tray()

    def load_config(self):
        """加载配置文件"""
        default_config = {
            "dark_time": "19:00",
            "light_time": "07:00",
            "task_dark": "启用深色模式",
            "task_light": "启用浅色模式",
            "start_when_available": True,  # 错过时间后启动时立即切换
            "apply_after_login": True,  # 设定时间后登入仍然修改
            "close_to_tray": True,  # 点右上角关闭时隐藏到托盘；最小化仍留在任务栏
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    # 合并默认配置
                    for key in default_config:
                        if key not in config:
                            config[key] = default_config[key]
                    return config
            except:
                return default_config
        return default_config
    
    def save_config(self):
        """保存配置文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            messagebox.showerror("错误", f"保存配置失败: {e}")
            return False
    
    def init_files(self):
        """初始化注册表文件和批处理文件"""
        # 创建注册表文件
        dark_reg_content = """Windows Registry Editor Version 5.00

[HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize]
"AppsUseLightTheme"=dword:00000000
"SystemUsesLightTheme"=dword:00000000
"""
        light_reg_content = """Windows Registry Editor Version 5.00

[HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize]
"AppsUseLightTheme"=dword:00000001
"SystemUsesLightTheme"=dword:00000001
"""
        
        try:
            with open(self.dark_reg_file, 'w', encoding='utf-8') as f:
                f.write(dark_reg_content)
            with open(self.light_reg_file, 'w', encoding='utf-8') as f:
                f.write(light_reg_content)
        except Exception as e:
            messagebox.showerror("错误", f"创建注册表文件失败: {e}")
        
        # 创建批处理文件 - 调用Python脚本执行切换（含刷新任务栏）
        python_exe = sys.executable if getattr(sys, 'frozen', False) else "python"
        script_path = os.path.join(self.app_dir, 'theme_switcher.py') if not getattr(sys, 'frozen', False) else sys.executable

        if getattr(sys, 'frozen', False):
            dark_bat_content = f'@echo off\n"{python_exe}" --apply-dark\n'
            light_bat_content = f'@echo off\n"{python_exe}" --apply-light\n'
        else:
            dark_bat_content = f'@echo off\n"{python_exe}" "{script_path}" --apply-dark\n'
            light_bat_content = f'@echo off\n"{python_exe}" "{script_path}" --apply-light\n'
        
        # 创建登录时检查并切换的批处理文件
        if getattr(sys, 'frozen', False):
            check_bat_content = f'''@echo off
REM 检查当前时间并应用相应主题
"{sys.executable}" --check-only
'''
        else:
            check_bat_content = f'''@echo off
REM 检查当前时间并应用相应主题
"{python_exe}" "{script_path}" --check-only
'''
        
        try:
            with open(self.dark_bat_file, 'w', encoding='gbk') as f:
                f.write(dark_bat_content)
            with open(self.light_bat_file, 'w', encoding='gbk') as f:
                f.write(light_bat_content)
            with open(self.check_bat_file, 'w', encoding='gbk') as f:
                f.write(check_bat_content)
        except Exception as e:
            messagebox.showerror("错误", f"创建批处理文件失败: {e}")
    
    def create_widgets(self):
        """创建GUI界面"""
        # 标题
        title_label = tk.Label(
            self.root, 
            text="Windows主题自动切换工具", 
            font=("微软雅黑", 16, "bold")
        )
        title_label.pack(pady=10)
        
        # 深色模式时间设置
        dark_frame = ttk.LabelFrame(self.root, text="深色模式设置", padding=10)
        dark_frame.pack(fill=tk.X, padx=20, pady=5)
        
        ttk.Label(dark_frame, text="切换时间:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.dark_time_var = tk.StringVar(value=self.config.get("dark_time", "19:00"))
        dark_time_entry = ttk.Entry(dark_frame, textvariable=self.dark_time_var, width=10)
        dark_time_entry.grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(dark_frame, text="(格式: HH:MM，如 19:00)").grid(row=0, column=2, sticky=tk.W, pady=5)
        
        # 浅色模式时间设置
        light_frame = ttk.LabelFrame(self.root, text="浅色模式设置", padding=10)
        light_frame.pack(fill=tk.X, padx=20, pady=5)
        
        ttk.Label(light_frame, text="切换时间:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.light_time_var = tk.StringVar(value=self.config.get("light_time", "07:00"))
        light_time_entry = ttk.Entry(light_frame, textvariable=self.light_time_var, width=10)
        light_time_entry.grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(light_frame, text="(格式: HH:MM，如 07:00)").grid(row=0, column=2, sticky=tk.W, pady=5)
        
        # 操作按钮区域
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=10)
        
        ttk.Button(
            button_frame, 
            text="应用设置", 
            command=self.apply_settings,
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame, 
            text="立即测试深色", 
            command=self.test_dark,
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame, 
            text="立即测试浅色", 
            command=self.test_light,
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        # 更多选项按钮（放在同一行）
        ttk.Button(
            button_frame,
            text="更多选项",
            command=self.show_more_options,
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        # 第二行按钮：刷新任务栏测试
        refresh_button_frame = ttk.Frame(self.root)
        refresh_button_frame.pack(pady=5)
        
        ttk.Button(
            refresh_button_frame,
            text="强制刷新任务栏",
            command=self.force_refresh_taskbar,
            width=20
        ).pack()
        
        # 任务状态显示
        status_frame = ttk.LabelFrame(self.root, text="任务状态", padding=10)
        status_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.status_text = tk.Text(status_frame, height=8, width=50, wrap=tk.WORD)
        self.status_text.pack(fill=tk.BOTH, expand=True)
        scrollbar = ttk.Scrollbar(status_frame, command=self.status_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.status_text.config(yscrollcommand=scrollbar.set)
        
        # 刷新状态
        self.refresh_status()
    
    def show_more_options(self):
        """显示更多选项窗口"""
        more_window = tk.Toplevel(self.root)
        more_window.title("更多选项")
        more_window.geometry("400x420")
        more_window.resizable(False, False)
        more_window.transient(self.root)
        more_window.grab_set()  # 模态窗口
        
        # 居中显示
        more_window.update_idletasks()
        x = (more_window.winfo_screenwidth() // 2) - (more_window.winfo_width() // 2)
        y = (more_window.winfo_screenheight() // 2) - (more_window.winfo_height() // 2)
        more_window.geometry(f"+{x}+{y}")
        
        # 标题
        title_label = tk.Label(
            more_window,
            text="高级设置",
            font=("微软雅黑", 12, "bold")
        )
        title_label.pack(pady=12)
        
        # 选项框架
        options_frame = ttk.Frame(more_window, padding=15)
        options_frame.pack(fill=tk.BOTH, expand=True)
        
        # 错过时间后启动时立即切换选项
        self.start_when_available_var = tk.BooleanVar(
            value=self.config.get("start_when_available", True)
        )
        
        checkbox1 = ttk.Checkbutton(
            options_frame,
            text="错过时间后启动时立即切换",
            variable=self.start_when_available_var
        )
        checkbox1.pack(anchor=tk.W, pady=3)
        
        # 说明文字1
        help_label1 = tk.Label(
            options_frame,
            text="如果电脑在设定时间未开机，下次开机时会立即执行切换任务",
            font=("微软雅黑", 9),
            foreground="gray",
            justify=tk.LEFT,
            wraplength=350
        )
        help_label1.pack(anchor=tk.W, pady=(0, 12))
        
        # 设定时间后登入仍然修改选项
        self.apply_after_login_var = tk.BooleanVar(
            value=self.config.get("apply_after_login", True)
        )
        
        checkbox2 = ttk.Checkbutton(
            options_frame,
            text="设定时间后登入仍然修改",
            variable=self.apply_after_login_var
        )
        checkbox2.pack(anchor=tk.W, pady=3)
        
        # 说明文字2
        help_label2 = tk.Label(
            options_frame,
            text="如果用户在设定时间之后才登录系统，仍然执行主题切换",
            font=("微软雅黑", 9),
            foreground="gray",
            justify=tk.LEFT,
            wraplength=350
        )
        help_label2.pack(anchor=tk.W, pady=(0, 12))

        # 关闭窗口行为（托盘）
        self.close_to_tray_var = tk.BooleanVar(
            value=self.config.get("close_to_tray", True)
        )
        checkbox3 = ttk.Checkbutton(
            options_frame,
            text="点右上角关闭时隐藏到系统托盘",
            variable=self.close_to_tray_var,
        )
        checkbox3.pack(anchor=tk.W, pady=3)
        help_label3 = tk.Label(
            options_frame,
            text="取消勾选则点关闭直接退出。最小化与系统自带行为一致，窗口仍在任务栏。",
            font=("微软雅黑", 9),
            foreground="gray",
            justify=tk.LEFT,
            wraplength=350,
        )
        help_label3.pack(anchor=tk.W, pady=(0, 15))
        
        # 按钮区域
        button_frame = ttk.Frame(more_window)
        button_frame.pack(pady=10)
        
        def save_and_close():
            self.config["start_when_available"] = self.start_when_available_var.get()
            self.config["apply_after_login"] = self.apply_after_login_var.get()
            self.config["close_to_tray"] = self.close_to_tray_var.get()
            self.save_config()
            more_window.destroy()
            messagebox.showinfo(
                "成功",
                "设置已保存！\n"
                "关闭/托盘相关已立即生效；若修改了上面的定时选项，请在主界面点击「应用设置」。",
            )
        
        ttk.Button(
            button_frame,
            text="保存",
            command=save_and_close,
            width=12
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame,
            text="取消",
            command=more_window.destroy,
            width=12
        ).pack(side=tk.LEFT, padx=5)
    
    def validate_time(self, time_str):
        """验证时间格式"""
        try:
            # 支持 24:00 表示午夜
            if time_str.strip() == "24:00":
                return True
            datetime.strptime(time_str, "%H:%M")
            return True
        except:
            return False
    
    def apply_settings(self):
        """应用设置"""
        dark_time = self.dark_time_var.get().strip()
        light_time = self.light_time_var.get().strip()
        
        # 验证时间格式
        if not self.validate_time(dark_time):
            messagebox.showerror("错误", "深色模式时间格式不正确！\n请使用 HH:MM 格式，如 19:00")
            return
        
        if not self.validate_time(light_time):
            messagebox.showerror("错误", "浅色模式时间格式不正确！\n请使用 HH:MM 格式，如 07:00")
            return
        
        # 保存配置
        self.config["dark_time"] = dark_time
        self.config["light_time"] = light_time
        if not self.save_config():
            return
        
        # 更新任务计划
        try:
            # 删除旧任务
            self.delete_task(self.config["task_dark"])
            self.delete_task(self.config["task_light"])
            
            # 创建新任务
            self.create_task(self.config["task_dark"], self.dark_bat_file, dark_time)
            self.create_task(self.config["task_light"], self.light_bat_file, light_time)
            
            # 如果启用了"设定时间后登入仍然修改"，创建登录时检查任务
            if self.config.get("apply_after_login", True):
                self.create_login_check_task()
                # 立即检查并切换主题
                self.check_and_apply_theme()
            else:
                # 删除登录检查任务（如果存在）
                self.delete_task("ThemeSwitcher_LoginCheck")
            
            messagebox.showinfo("成功", "设置已应用！\n任务计划已更新。")
            self.refresh_status()
        except Exception as e:
            messagebox.showerror("错误", f"应用设置失败: {e}")
    
    def create_task(self, task_name, bat_file, time_str):
        """创建计划任务"""
        # 24:00 转为 00:00 供 schtasks 使用
        if time_str.strip() == "24:00":
            time_str = "00:00"
        hour, minute = time_str.split(":")
        cmd = [
            "schtasks", "/create",
            "/tn", task_name,
            "/tr", bat_file,
            "/sc", "daily",
            "/st", f"{hour}:{minute}",
            "/f"
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='gbk')
        
        if result.returncode != 0:
            raise Exception(f"创建任务失败: {result.stderr}")
        
        # 根据配置设置"错过开始时间时立即启动"
        start_when_available = self.config.get("start_when_available", True)
        try:
            import subprocess as sp
            value = "$true" if start_when_available else "$false"
            ps_cmd = f'$task = Get-ScheduledTask -TaskName "{task_name}"; $task.Settings.StartWhenAvailable = {value}; Set-ScheduledTask -InputObject $task'
            sp.run(["powershell", "-Command", ps_cmd], capture_output=True)
        except:
            pass
    
    def create_login_check_task(self):
        """创建登录时检查并切换主题的任务"""
        task_name = "ThemeSwitcher_LoginCheck"
        try:
            # 删除旧任务（如果存在）
            self.delete_task(task_name)
            
            # 创建新任务：在用户登录时运行
            cmd = [
                "schtasks", "/create",
                "/tn", task_name,
                "/tr", self.check_bat_file,
                "/sc", "onlogon",  # 用户登录时触发
                "/f"
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='gbk')
            
            if result.returncode != 0:
                # 如果创建失败，尝试使用PowerShell创建
                try:
                    ps_cmd = f'''
$action = New-ScheduledTaskAction -Execute "{self.check_bat_file}"
$trigger = New-ScheduledTaskTrigger -AtLogOn
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName "{task_name}" -Action $action -Trigger $trigger -Settings $settings -Force
'''
                    subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True)
                except:
                    pass
        except:
            pass
    
    def delete_task(self, task_name):
        """删除计划任务"""
        try:
            subprocess.run(
                ["schtasks", "/delete", "/tn", task_name, "/f"],
                capture_output=True,
                check=False
            )
        except:
            pass
    
    def test_dark(self):
        """测试深色模式"""
        try:
            subprocess.run(
                ["reg", "import", self.dark_reg_file],
                check=True,
                capture_output=True
            )
            # 刷新任务栏
            self.refresh_taskbar()
            messagebox.showinfo("成功", "已切换到深色模式！\n如果任务栏未更新，请注销或重启系统。")
        except Exception as e:
            messagebox.showerror("错误", f"切换失败: {e}")
    
    def test_light(self):
        """测试浅色模式"""
        try:
            subprocess.run(
                ["reg", "import", self.light_reg_file],
                check=True,
                capture_output=True
            )
            # 刷新任务栏
            self.refresh_taskbar()
            messagebox.showinfo("成功", "已切换到浅色模式！\n如果任务栏未更新，请注销或重启系统。")
        except Exception as e:
            messagebox.showerror("错误", f"切换失败: {e}")
    
    def refresh_status(self):
        """刷新任务状态"""
        self.status_text.delete(1.0, tk.END)
        
        dark_task = self.config["task_dark"]
        light_task = self.config["task_light"]
        
        # 检查深色模式任务
        try:
            result = subprocess.run(
                ["schtasks", "/query", "/tn", dark_task, "/fo", "list"],
                capture_output=True,
                text=True,
                encoding='gbk'
            )
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                next_run = "未找到"
                for line in lines:
                    if "下次运行时间" in line:
                        next_run = line.split(":", 1)[1].strip()
                        break
                self.status_text.insert(tk.END, f"✓ 深色模式任务: 已创建\n")
                self.status_text.insert(tk.END, f"  下次运行: {next_run}\n")
                self.status_text.insert(tk.END, f"  时间: {self.config['dark_time']}\n\n")
            else:
                self.status_text.insert(tk.END, f"✗ 深色模式任务: 未创建\n\n")
        except:
            self.status_text.insert(tk.END, f"✗ 深色模式任务: 检查失败\n\n")
        
        # 检查浅色模式任务
        try:
            result = subprocess.run(
                ["schtasks", "/query", "/tn", light_task, "/fo", "list"],
                capture_output=True,
                text=True,
                encoding='gbk'
            )
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                next_run = "未找到"
                for line in lines:
                    if "下次运行时间" in line:
                        next_run = line.split(":", 1)[1].strip()
                        break
                self.status_text.insert(tk.END, f"✓ 浅色模式任务: 已创建\n")
                self.status_text.insert(tk.END, f"  下次运行: {next_run}\n")
                self.status_text.insert(tk.END, f"  时间: {self.config['light_time']}\n")
            else:
                self.status_text.insert(tk.END, f"✗ 浅色模式任务: 未创建\n")
        except:
            self.status_text.insert(tk.END, f"✗ 浅色模式任务: 检查失败\n")
    
    def check_and_apply_theme(self):
        """检查当前时间应该是什么模式，并执行切换"""
        try:
            # 获取当前时间
            now = datetime.now()
            current_time = now.time()
            current_time_str = current_time.strftime("%H:%M")
            
            # 解析配置的时间
            dark_time_str = self.config.get("dark_time", "19:00")
            light_time_str = self.config.get("light_time", "07:00")
            
            # 24:00 等同于 00:00
            if dark_time_str.strip() == "24:00":
                dark_time_str = "00:00"
            if light_time_str.strip() == "24:00":
                light_time_str = "00:00"
            
            dark_time = datetime.strptime(dark_time_str, "%H:%M").time()
            light_time = datetime.strptime(light_time_str, "%H:%M").time()
            
            # 判断当前应该是什么模式
            # 如果浅色时间 < 深色时间（如 07:00 < 19:00）
            if light_time < dark_time:
                # 07:00-19:00 之间是浅色模式，19:00-07:00 是深色模式
                if light_time <= current_time < dark_time:
                    should_be_light = True
                else:
                    should_be_light = False
            else:
                # 如果浅色时间 > 深色时间（如 19:00 < 07:00，跨天情况）
                # 19:00-07:00 之间是深色模式，07:00-19:00 是浅色模式
                if dark_time <= current_time < light_time:
                    should_be_light = False
                else:
                    should_be_light = True
            
            # 执行切换
            if should_be_light:
                self.apply_light_mode()
                # 在状态栏显示信息
                self.root.after(100, lambda: self.show_status_message(
                    f"检测到当前时间 {current_time_str}，已切换到浅色模式"
                ))
            else:
                self.apply_dark_mode()
                # 在状态栏显示信息
                self.root.after(100, lambda: self.show_status_message(
                    f"检测到当前时间 {current_time_str}，已切换到深色模式"
                ))
                
        except Exception as e:
            # 静默失败，不影响程序启动
            pass
    
    def show_status_message(self, message):
        """在状态文本框中显示消息"""
        try:
            self.status_text.insert(tk.END, f"\n{message}\n")
            self.status_text.see(tk.END)
        except:
            pass
    
    def apply_light_mode(self):
        """应用浅色模式"""
        try:
            subprocess.run(
                ["reg", "import", self.light_reg_file],
                check=False,
                capture_output=True
            )
            # 刷新任务栏
            self.refresh_taskbar()
        except:
            pass
    
    def apply_dark_mode(self):
        """应用深色模式"""
        try:
            subprocess.run(
                ["reg", "import", self.dark_reg_file],
                check=False,
                capture_output=True
            )
            # 刷新任务栏
            self.refresh_taskbar()
        except:
            pass
    
    def refresh_taskbar(self):
        """刷新任务栏和系统主题"""
        try:
            # 方法1: 发送WM_SETTINGCHANGE消息刷新系统设置
            HWND_BROADCAST = 0xFFFF
            WM_SETTINGCHANGE = 0x001A
            SMTO_ABORTIFHUNG = 0x0002
            
            ctypes.windll.user32.SendMessageTimeoutW(
                HWND_BROADCAST,
                WM_SETTINGCHANGE,
                0,
                ctypes.c_wchar_p("ImmersiveColorSet"),
                SMTO_ABORTIFHUNG,
                1000,
                None
            )
        except:
            pass
    
    def force_refresh_taskbar(self):
        """强制刷新任务栏（重启资源管理器）"""
        try:
            result = messagebox.askyesno(
                "确认",
                "此操作将重启Windows资源管理器，\n"
                "任务栏会短暂消失后重新出现。\n"
                "这可以确保任务栏主题完全更新。\n\n"
                "是否继续？"
            )
            if result:
                # 重启资源管理器
                subprocess.run(
                    ["taskkill", "/F", "/IM", "explorer.exe"],
                    check=False,
                    capture_output=True
                )
                import time
                time.sleep(0.5)
                subprocess.run(
                    ["start", "explorer.exe"],
                    shell=True,
                    check=False,
                    capture_output=True
                )
                messagebox.showinfo("成功", "资源管理器已重启，任务栏应该已更新！")
        except Exception as e:
            messagebox.showerror("错误", f"刷新失败: {e}")

    def _make_tray_image(self, image_mod, draw_mod):
        size = 64
        img = image_mod.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = draw_mod.Draw(img)
        margin = 6
        try:
            draw.rounded_rectangle(
                (margin, margin, size - margin, size - margin),
                radius=12,
                fill=(52, 120, 219, 255),
            )
        except Exception:
            draw.ellipse(
                (margin, margin, size - margin, size - margin),
                fill=(52, 120, 219, 255),
            )
        return img

    def _init_tray(self):
        try:
            import pystray
            from PIL import Image, ImageDraw
        except ImportError:
            self._tray_icon = None
            return

        self.root.protocol("WM_DELETE_WINDOW", self._on_user_close_window)

        tray_image = self._make_tray_image(Image, ImageDraw)
        menu = pystray.Menu(
            pystray.MenuItem("显示主窗口", self._tray_menu_show, default=True),
            pystray.MenuItem("退出", self._tray_menu_exit),
        )
        self._tray_icon = pystray.Icon(
            "ThemeSwitcher",
            tray_image,
            "Windows主题自动切换",
            menu,
        )
        self._tray_icon.visible = False
        threading.Thread(target=self._tray_icon.run, daemon=True).start()

    def _on_user_close_window(self):
        """处理用户点击窗口关闭按钮"""
        if self._tray_icon is not None and self.config.get("close_to_tray", True):
            # 隐藏到托盘
            self._hide_to_tray()
            return
        # 如果不启用托盘功能，直接退出
        self._stop_tray_icon_safe()
        try:
            self.root.destroy()
        except tk.TclError:
            pass

    def _stop_tray_icon_safe(self):
        tid = self._tray_icon
        if tid is None:
            return
        try:
            tid.stop()
        except Exception:
            pass
        self._tray_icon = None

    def _hide_to_tray(self):
        if self._tray_icon is None:
            return
        try:
            self._tray_icon.visible = True
        except Exception:
            pass
        try:
            self.root.withdraw()
        except tk.TclError:
            pass

    def _show_from_tray(self):
        if self._tray_icon is not None:
            try:
                self._tray_icon.visible = False
            except Exception:
                pass
        try:
            self.root.deiconify()
            self.root.state("normal")
            self.root.lift()
            self.root.after_idle(lambda: self._safe_focus_main())
        except tk.TclError:
            pass

    def _safe_focus_main(self):
        try:
            self.root.focus_force()
        except tk.TclError:
            pass

    def _tray_menu_show(self, icon, item):
        self.root.after(0, self._show_from_tray)

    def _tray_menu_exit(self, icon, item):
        def quit_all():
            try:
                icon.stop()
            except Exception:
                pass
            self._tray_icon = None
            try:
                self.root.destroy()
            except tk.TclError:
                pass

        self.root.after(0, quit_all)


def apply_theme_standalone(mode):
    """独立模式应用主题（不需要GUI）"""
    app_dir = os.path.dirname(os.path.abspath(__file__)) if not getattr(sys, 'frozen', False) else os.path.dirname(sys.executable)
    dark_reg_file = os.path.join(app_dir, "EnableDarkMode.reg")
    light_reg_file = os.path.join(app_dir, "EnableLightMode.reg")
    reg_file = dark_reg_file if mode == "dark" else light_reg_file
    
    try:
        # 写入注册表
        subprocess.run(
            ["reg", "import", reg_file],
            check=False,
            capture_output=True
        )
        # 刷新任务栏通知
        HWND_BROADCAST = 0xFFFF
        WM_SETTINGCHANGE = 0x001A
        SMTO_ABORTIFHUNG = 0x0002
        ctypes.windll.user32.SendMessageTimeoutW(
            HWND_BROADCAST,
            WM_SETTINGCHANGE,
            0,
            ctypes.c_wchar_p("ImmersiveColorSet"),
            SMTO_ABORTIFHUNG,
            1000,
            None
        )
    except:
        pass


def main():
    # 命令行模式处理
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        
        # 直接应用深色模式
        if arg == "--apply-dark":
            apply_theme_standalone("dark")
            return
        
        # 直接应用浅色模式
        if arg == "--apply-light":
            apply_theme_standalone("light")
            return
        
        # 检查当前时间并应用对应主题
        if arg == "--check-only":
            app_dir = os.path.dirname(os.path.abspath(__file__)) if not getattr(sys, 'frozen', False) else os.path.dirname(sys.executable)
            config_file = os.path.join(app_dir, "config.json")
            
            if os.path.exists(config_file):
                try:
                    with open(config_file, 'r', encoding='utf-8') as f:
                        config = json.load(f)
                    
                    if config.get("apply_after_login", True):
                        now = datetime.now()
                        current_time = now.time()
                        dark_time_str = config.get("dark_time", "19:00")
                        light_time_str = config.get("light_time", "07:00")
                        # 24:00 等同于 00:00
                        if dark_time_str.strip() == "24:00":
                            dark_time_str = "00:00"
                        if light_time_str.strip() == "24:00":
                            light_time_str = "00:00"
                        dark_time = datetime.strptime(dark_time_str, "%H:%M").time()
                        light_time = datetime.strptime(light_time_str, "%H:%M").time()
                        
                        if light_time < dark_time:
                            should_be_light = light_time <= current_time < dark_time
                        else:
                            should_be_light = not (dark_time <= current_time < light_time)
                        
                        apply_theme_standalone("light" if should_be_light else "dark")
                except:
                    pass
            return
    
    # 正常GUI模式
    root = tk.Tk()
    app = ThemeSwitcher(root)
    root.mainloop()


if __name__ == "__main__":
    main()

