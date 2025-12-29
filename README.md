# Windows主题自动切换工具

一个简单的Windows 10/11主题自动切换工具，支持通过GUI界面设置深色/浅色模式的自动切换时间。

## 功能特点

- 🎨 图形化界面，操作简单
- ⏰ 自定义深色/浅色模式切换时间
- 🔄 自动创建Windows计划任务
- ✅ 立即测试功能，实时查看效果
- 📊 任务状态实时显示

## 使用方法

### 方式一：直接运行Python脚本

1. 确保已安装Python 3.7+
2. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```
3. 运行程序：
   ```bash
   python theme_switcher.py
   ```

### 方式二：使用打包好的exe

1. 打包exe（需要先安装pyinstaller）：
   ```bash
   python build_exe.py
   ```
   或者手动打包：
   ```bash
   pyinstaller --onefile --windowed --name=ThemeSwitcher theme_switcher.py
   ```

2. 运行生成的exe文件（位于 `dist/ThemeSwitcher.exe`）

## 使用说明

1. **设置切换时间**
   - 在"深色模式设置"中输入深色模式切换时间（如 19:00）
   - 在"浅色模式设置"中输入浅色模式切换时间（如 07:00）
   - 时间格式：HH:MM（24小时制）

2. **应用设置**
   - 点击"应用设置"按钮
   - 程序会自动创建或更新Windows计划任务

3. **测试功能**
   - 点击"立即测试深色"或"立即测试浅色"按钮
   - 可以立即查看主题切换效果

4. **查看状态**
   - 在"任务状态"区域可以查看计划任务的创建状态和下次运行时间

## 注意事项

- 需要管理员权限才能创建计划任务
- 主题切换可能需要注销或重启系统才能完全生效
- 如果电脑在指定时间未开机，任务会在下次开机时立即执行

## 文件说明

- `theme_switcher.py` - 主程序文件
- `build_exe.py` - 打包脚本
- `config.json` - 配置文件（自动生成）
- `EnableDarkMode.reg` - 深色模式注册表文件（自动生成）
- `EnableLightMode.reg` - 浅色模式注册表文件（自动生成）
- `EnableDarkMode.bat` - 深色模式批处理文件（自动生成）
- `EnableLightMode.bat` - 浅色模式批处理文件（自动生成）

## 许可证

MIT License

