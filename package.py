import os
import subprocess
import shutil
from pathlib import Path
import sys
import tkinter as tk
from tkinter import messagebox
# python package.py
# 配置常量
APP_NAME = "智慧社区系统"
# 允许的EXE文件名列表（校验用）
ALLOWED_EXE_NAMES = ["黄顺欣的智慧社区系统.exe", "智慧社区系统.exe"]

def check_environment():
    """检查打包环境"""
    print("🔍 检查打包环境...")
    try:
        import PyInstaller
        print(f"✅ PyInstaller 已安装 (版本: {PyInstaller.__version__})")
    except ImportError:
        print("❌ PyInstaller 未安装")
        return False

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

def package_system():
    """打包智慧社区系统为 Windows exe（文件夹模式，稳定版）"""
    root_dir = Path(__file__).parent
    print(f"📁 项目根目录: {root_dir}")
    os.chdir(root_dir)

    main_script = root_dir / "main.py"
    if not main_script.exists():
        raise FileNotFoundError(f"❌ 主程序入口不存在: {main_script}")
    print(f"✅ 找到主程序: {main_script}")

    # 数据资源
    db_src = root_dir / "data" / "smart_community.db"
    config_dir = root_dir / "config"
    backup_dir = root_dir / "backup"

    # 输出目录
    dist_dir = root_dir / APP_NAME
    if dist_dir.exists():
        shutil.rmtree(dist_dir)
    dist_dir.mkdir(exist_ok=True)

    print("🔄 正在准备打包...")
    # ====================== 重点修改后的pyinstaller命令 ======================
    cmd = [
        "pyinstaller",
        "--windowed",
        "--name", APP_NAME,
        "--distpath", str(dist_dir),
        "--workpath", str(root_dir / "build"),
        "--specpath", str(root_dir),

        "--add-data", f"{root_dir / 'src'};src",
        "--add-data", f"{db_src};data",
        "--add-data", f"{config_dir};config",
        "--add-data", f"{backup_dir};backup",

        "--hidden-import", "tkinter",
        "--hidden-import", "tkinter.ttk",
        "--hidden-import", "tkinter.filedialog",
        "--hidden-import", "tkinter.messagebox",
        "--hidden-import", "tkinter.simpledialog",

        "--hidden-import", "matplotlib",
        "--hidden-import", "matplotlib.backends.backend_tkagg",
        "--hidden-import", "matplotlib.pyplot",
        "--hidden-import", "PIL",
        "--hidden-import", "numpy",
        "--hidden-import", "sqlite3",
        "--hidden-import", "_sqlite3",
        "--hidden-import", "configparser",

        "--hidden-import", "_configparser",


        str(main_script)
    ]



    # ======================================================================
    try:
        print("🚀 开始打包，请稍候...（PyInstaller日志直接输出在下方）")
        print(f"📦 执行命令: {' '.join(cmd)}")
        # 不捕获输出，stdout/stderr直接继承到当前控制台，不再有编码解码问题
        result = subprocess.run(cmd, check=True)
        print("✅ PyInstaller打包执行完成")
    except subprocess.CalledProcessError as e:
        print(f"❌ PyInstaller返回非0退出码，打包失败，returncode={e.returncode}")
        return False
    except Exception as e:
        print(f"❌ 打包异常: {e}")
        import traceback
        traceback.print_exc()
        return False


    exe_file = dist_dir / f"{APP_NAME}.exe"
    if not exe_file.exists():
        print("❌ 打包失败：未生成 EXE 文件")
        return False

    print(f"🎉 exe生成成功：{exe_file}")
    copy_runtime_files(root_dir, dist_dir)
    create_readme(dist_dir)
    show_final_info(dist_dir, exe_file)
    return True

def copy_runtime_files(root_dir, dist_dir):
    """复制运行时必要的文件"""
    print("📋 复制运行时文件...")
    (dist_dir / "data").mkdir(exist_ok=True)
    (dist_dir / "config").mkdir(exist_ok=True)
    (dist_dir / "backup").mkdir(exist_ok=True)
    (dist_dir / "logs").mkdir(exist_ok=True)

    db_src = root_dir / "data" / "smart_community.db"
    db_dst = dist_dir / "data" / "smart_community.db"
    if db_src.exists():
        shutil.copy2(db_src, db_dst)
        print(f"✅ 数据库文件已复制")
    else:
        print("⚠️ 警告: 数据库文件不存在，请先运行系统生成数据库")

def create_readme(dist_dir):
    readme_content = f"""# {APP_NAME} - 使用说明
## 程序说明
本程序是黄顺欣开发的智慧社区信息管理系统。
> ⚠️【重要】本版本为文件夹分发版，**必须整体打包文件夹发送，不能单独提取exe运行！**

1. **文件名校验**：程序启动校验exe名称，修改文件名将无法启动
   允许名称：
   - 黄顺欣的智慧社区系统.exe
   - 智慧社区系统.exe
2. **数据安全**：data文件夹存放数据库，不要删除
3. 默认管理员账号: admin / Admin123
4. 默认居民账号：身份证号 / 身份证后六位

## 系统要求
- Windows10/11，2GB以上内存
## 技术支持
开发者：黄顺欣
"""
    readme_file = dist_dir / "使用说明.txt"
    with open(readme_file, 'w', encoding='utf-8') as f:
        f.write(readme_content)

def show_final_info(dist_dir, exe_file):
    print("\n" + "="*60)
    print("🎊 打包完成！【文件夹稳定版】")
    print("="*60)
    print(f"📁 输出目录: {dist_dir}")
    print(f"🖥️  主程序exe: {exe_file.name}")
    print("⚠️ 重点提醒：")
    print("  1. 不要单独拷贝exe，必须整个文件夹一起分发！")
    print("  2. 不再存在解压dll报错问题！")
    print("  3. 依然有文件名保护，改名会启动失败")
    print("="*60)

def clean_build_files():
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
    print(f"{APP_NAME} - 打包工具【稳定文件夹版】")
    print("=" * 50)
    # tkinter预检查
    try:
        import tkinter as tk
        from tkinter import ttk
        from tkinter import messagebox
        print("✅ tkinter 导入测试通过")
    except ImportError as e:
        print(f"❌ tkinter 导入失败: {e}")
        sys.exit(1)

    if not check_environment():
        print("❌ 环境检查失败，请先安装依赖")
        sys.exit(1)

    clean_build_files()
    success = package_system()
    clean_build_files()
    if success:
        print("\n🎉 所有操作完成！")
    else:
        print("\n💥 打包失败，请查看上面日志")
        sys.exit(1)
