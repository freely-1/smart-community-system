# package.py
import os
import subprocess
import shutil
from pathlib import Path
import sys
import hashlib
import tkinter as tk
from tkinter import messagebox

# 配置常量
APP_NAME = "黄顺欣的智慧社区系统"
ALLOWED_EXE_NAMES = ["智慧社区管理系统"]  # 允许的EXE文件名列表

def check_environment():
    """检查打包环境"""
    print("🔍 检查打包环境...")
    
    # 检查 PyInstaller
    try:
        import PyInstaller
        print(f"✅ PyInstaller 已安装 (版本: {PyInstaller.__version__})")
    except ImportError:
        print("❌ PyInstaller 未安装")
        return False
    
    # 检查其他依赖
    dependencies = [
        ('matplotlib', 'matplotlib'),
        ('Pillow', 'PIL'),
        ('numpy', 'numpy'),
        ('tkinter', 'tkinter'),
    ]
    
    for package_name, import_name in dependencies:
        try:
            __import__(import_name)
            print(f"✅ {package_name} 已安装")
        except ImportError as e:
            print(f"❌ {package_name} 未安装: {e}")
            return False
    
    return True

def add_exe_validation_to_main():
    """在main.py中添加EXE文件名验证代码"""
    root_dir = Path(__file__).parent
    main_script = root_dir / "main.py"
    
    if not main_script.exists():
        raise FileNotFoundError(f"❌ 主程序入口不存在: {main_script}")
    
    # 读取原始内容
    with open(main_script, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已经添加了验证代码
    if "def validate_exe_filename():" in content:
        print("✅ main.py 中已存在EXE验证代码")
        return True
    
    # 在文件开头添加验证代码
    validation_code = '''
# === EXE文件名验证 ===
import sys
import os
import tkinter as tk
from tkinter import messagebox

def validate_exe_filename():
    """验证EXE文件名是否被修改"""
    # 允许的文件名列表
    allowed_names = ["黄顺欣的智慧社区系统", "智慧社区系统", "黄顺欣的智慧社区系统.exe", "智慧社区系统.exe"]
    
    # 获取当前EXE文件名（不带路径）
    if getattr(sys, 'frozen', False):
        # 打包后的EXE路径
        exe_path = sys.executable
    else:
        # 开发环境
        exe_path = sys.argv[0]
    
    current_name = os.path.basename(exe_path)
    
    # 检查文件名是否在允许列表中
    if current_name not in allowed_names:
        # 创建隐藏的tkinter窗口来显示错误消息
        root = tk.Tk()
        root.withdraw()  # 隐藏主窗口
        
        # 显示错误消息
        messagebox.showerror(
            "启动失败",
            f"程序文件名已被修改！\\n\\n"
            f"当前文件名: {current_name}\\n"
            f"允许的文件名: 黄顺欣的智慧社区系统.exe 或 智慧社区系统.exe\\n\\n"
            f"请将文件名改回允许的名称后重新启动程序。"
        )
        
        # 等待用户点击确定
        root.destroy()
        sys.exit(1)  # 退出程序
    
    return True

# 在程序启动时立即验证文件名
validate_exe_filename()
# === EXE文件名验证结束 ===

'''
    
    # 找到第一个非空行（跳过可能的编码声明）
    lines = content.split('\n')
    insert_index = 0
    
    # 寻找import语句的位置
    for i, line in enumerate(lines):
        if line.strip().startswith('import ') or line.strip().startswith('from '):
            insert_index = i
            break
    
    # 插入验证代码
    lines.insert(insert_index, validation_code)
    new_content = '\n'.join(lines)
    
    # 备份原始文件
    backup_file = main_script.with_suffix('.py.backup')
    shutil.copy2(main_script, backup_file)
    print(f"✅ 已备份原始main.py到: {backup_file}")
    
    # 写入新内容
    with open(main_script, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ 已在main.py中添加EXE文件名验证代码")
    return True

def restore_main_backup():
    """恢复main.py的备份"""
    root_dir = Path(__file__).parent
    main_script = root_dir / "main.py"
    backup_file = main_script.with_suffix('.py.backup')
    
    if backup_file.exists():
        shutil.copy2(backup_file, main_script)
        backup_file.unlink()
        print("✅ 已恢复main.py的原始版本")

def package_system():
    """打包智慧社区系统为 Windows exe 文件"""
    
    # 1. 项目根目录
    root_dir = Path(__file__).parent
    print(f"📁 项目根目录: {root_dir}")
    
    # 2. 切换到项目目录
    os.chdir(root_dir)
    
    # 3. 添加EXE验证代码到main.py
    if not add_exe_validation_to_main():
        print("❌ 添加EXE验证代码失败")
        return False
    
    # 4. 主程序入口
    main_script = root_dir / "main.py"
    
    if not main_script.exists():
        raise FileNotFoundError(f"❌ 主程序入口不存在: {main_script}")
    
    print(f"✅ 找到主程序: {main_script}")
    
    # 5. 数据库文件路径
    db_src = root_dir / "data" / "smart_community.db"
    config_dir = root_dir / "config"
    
    # 6. 输出目录 - 使用自定义名称
    dist_dir = root_dir / APP_NAME
    if dist_dir.exists():
        shutil.rmtree(dist_dir)  # 清理旧目录
    dist_dir.mkdir(exist_ok=True)
    
    # 7. 备份目录
    backup_dir = root_dir / "backup"
    backup_dir.mkdir(exist_ok=True)
    
    print("🔄 正在准备打包...")
    
    # 8. PyInstaller 打包命令 - 使用自定义名称
    cmd = [
        "pyinstaller",
        "--onefile",
        "--windowed",
        "--name", APP_NAME,  # 使用自定义名称
        "--distpath", str(dist_dir),
        "--workpath", str(root_dir / "build"),
        "--specpath", str(root_dir),
        
        # 包含数据文件
        "--add-data", f"{db_src};data",
        "--add-data", f"{config_dir};config",
        "--add-data", f"{backup_dir};backup",
        "--add-data", f"{root_dir / 'src'};src",
        
        # 关键修复：tkinter 相关隐藏导入
        "--hidden-import", "tkinter",
        "--hidden-import", "tkinter.ttk",
        "--hidden-import", "tkinter.filedialog",
        "--hidden-import", "tkinter.messagebox",
        "--hidden-import", "tkinter.simpledialog",
        
        # 项目模块
        "--hidden-import", "src",
        "--hidden-import", "src.controller",
        "--hidden-import", "src.core", 
        "--hidden-import", "src.view",
        "--hidden-import", "src.model",
        
        # 图形相关
        "--hidden-import", "matplotlib",
        "--hidden-import", "matplotlib.backends.backend_tkagg",
        "--hidden-import", "matplotlib.pyplot",
        "--hidden-import", "matplotlib.figure",
        "--hidden-import", "PIL",
        "--hidden-import", "PIL.Image",
        "--hidden-import", "PIL.ImageTk",
        "--hidden-import", "PIL._tkinter_finder",
        "--hidden-import", "numpy",
        
        # 其他可能需要的模块
        "--hidden-import", "sqlite3",
        "--hidden-import", "json",
        "--hidden-import", "os",
        "--hidden-import", "sys",
        "--hidden-import", "pathlib",
        
        # 使用 collect-all 确保包含所有子模块
        "--collect-all", "tkinter",
        "--collect-all", "matplotlib",
        "--collect-all", "PIL",
        
        # 添加图标（如果需要）
        # "--icon", str(root_dir / "assets" / "app.ico"),
        
        str(main_script)
    ]
    
    try:
        print("🚀 开始打包，请稍候...（预计耗时 2-5 分钟）")
        print(f"📦 执行命令: {' '.join(cmd)}")
        
        # 执行打包命令
        result = subprocess.run(cmd, check=True, capture_output=True, text=True, encoding='utf-8')
        print("✅ 打包命令执行完成")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 打包失败: {e}")
        if e.stderr:
            print(f"错误输出: {e.stderr}")
        if e.stdout:
            print(f"标准输出: {e.stdout}")
        restore_main_backup()
        return False
    except Exception as e:
        print(f"❌ 打包过程出错: {e}")
        import traceback
        traceback.print_exc()
        restore_main_backup()
        return False
    
    # 9. 验证打包结果
    exe_file = dist_dir / f"{APP_NAME}.exe"
    if exe_file.exists():
        print(f"🎉 打包成功！EXE 文件位置: {exe_file}")
        
        # 10. 复制必要的运行时文件
        copy_runtime_files(root_dir, dist_dir)
        
        # 11. 创建说明文件
        create_readme(dist_dir)
        
        # 12. 显示最终信息
        show_final_info(dist_dir, exe_file)
        
        # 恢复main.py的原始版本
        restore_main_backup()
        
        return True
    else:
        print("❌ 打包失败：未生成 EXE 文件")
        restore_main_backup()
        return False

def copy_runtime_files(root_dir, dist_dir):
    """复制运行时必要的文件"""
    print("📋 复制运行时文件...")
    
    # 确保目标目录存在
    (dist_dir / "data").mkdir(exist_ok=True)
    (dist_dir / "config").mkdir(exist_ok=True)
    (dist_dir / "backup").mkdir(exist_ok=True)
    (dist_dir / "logs").mkdir(exist_ok=True)  # 添加日志目录
    
    # 复制数据库文件
    db_src = root_dir / "data" / "smart_community.db"
    db_dst = dist_dir / "data" / "smart_community.db"
    if db_src.exists():
        shutil.copy2(db_src, db_dst)
        print(f"✅ 数据库文件已复制: {db_dst}")
    else:
        print("⚠️ 警告: 数据库文件不存在，请先运行系统生成数据库")
    
    # 复制配置文件
    config_src = root_dir / "config"
    config_dst = dist_dir / "config"
    if config_src.exists():
        if config_dst.exists():
            shutil.rmtree(config_dst)
        shutil.copytree(config_src, config_dst)
        print(f"✅ 配置文件已复制: {config_dst}")
    
    # 复制备份目录（如果存在）
    backup_src = root_dir / "backup"
    backup_dst = dist_dir / "backup"
    if backup_src.exists():
        if backup_dst.exists():
            shutil.rmtree(backup_dst)
        shutil.copytree(backup_src, backup_dst)
        print(f"✅ 备份文件已复制: {backup_dst}")

def create_readme(dist_dir):
    """创建说明文件"""
    readme_content = f"""# {APP_NAME} - 使用说明

## 程序说明
本程序是黄顺欣开发的智慧社区信息管理系统。

## 重要提示
1. **请不要修改程序文件名**：程序启动时会检查文件名，如果文件名被修改，程序将无法启动
2. **允许的文件名**：
   - {APP_NAME}.exe
3. **数据安全**：所有数据保存在程序同一目录下，请勿删除data文件夹

## 使用方法
1. 双击 "{APP_NAME}.exe" 运行程序
2. 默认管理员账号: admin / Admin123
3. 默认居民账号：身份证号 / 身份证后六位
4. 如需备份数据，请复制整个 "{APP_NAME}" 文件夹

## 系统要求
- Windows 7/8/10/11
- 至少 2GB 内存
- 500MB 可用磁盘空间

## 技术支持
如有问题，请联系开发者黄顺欣。

"""
    
    readme_file = dist_dir / "使用说明.txt"
    with open(readme_file, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    print(f"✅ 已创建使用说明文件: {readme_file}")

def show_final_info(dist_dir, exe_file):
    """显示最终信息"""
    print("\n" + "="*60)
    print("🎊 打包完成！")
    print("="*60)
    print(f"📁 输出目录: {dist_dir}")
    print(f"🖥️  主程序: {exe_file.name}")
    print(f"📋 使用说明: {dist_dir / '使用说明.txt'}")
    print(f"💾 数据库: {dist_dir / 'data' / 'smart_community.db'}")
    print(f"⚙️  配置: {dist_dir / 'config'}")
    print(f"📦 备份: {dist_dir / 'backup'}")
    print(f"📝 日志: {dist_dir / 'logs'}")
    print("\n⚠️  重要提示:")
    print("  1. 请勿修改EXE文件名，否则程序无法启动")
    print("  2. 允许的文件名: '黄顺欣的智慧社区系统.exe' 或 '智慧社区系统.exe'")
    print("  3. 如需分发，请压缩整个文件夹")
    print("="*60)

def clean_build_files():
    """清理打包临时文件"""
    root_dir = Path(__file__).parent
    build_dir = root_dir / "build"
    spec_file = root_dir / f"{APP_NAME}.spec"
    
    if build_dir.exists():
        shutil.rmtree(build_dir)
        print("✅ 清理 build 目录")
    
    if spec_file.exists():
        spec_file.unlink()
        print("✅ 清理 spec 文件")

if __name__ == "__main__":
    print(f"{APP_NAME} - 打包工具")
    print("=" * 50)
    
    # 首先检查代码中的导入问题
    print("🔍 检查代码导入...")
    try:
        # 测试 tkinter 导入
        import tkinter as tk
        from tkinter import ttk
        from tkinter import messagebox
        print("✅ tkinter 导入测试通过")
    except ImportError as e:
        print(f"❌ tkinter 导入失败: {e}")
        sys.exit(1)
    
    # 检查环境
    if not check_environment():
        print("❌ 环境检查失败，请先安装必要的依赖包")
        sys.exit(1)
    
    # 清理旧文件
    clean_build_files()
    
    # 执行打包
    success = package_system()
    
    # 清理临时文件
    clean_build_files()
    
    if success:
        print("\n🎉 所有操作完成！")
        print(f"📦 打包结果位于: '{APP_NAME}' 文件夹")
        print(f"⚠️  注意: EXE文件具有文件名保护，修改文件名将无法启动")
    else:
        print("\n💥 打包失败，请检查错误信息")
        sys.exit(1)