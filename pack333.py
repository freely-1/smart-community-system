# package.py
import os
import subprocess
import shutil
from pathlib import Path
import sys
import time

def check_environment():
    """检查打包环境"""
    print("🔍 检查打包环境...")
    
    # 检查 PyInstaller
    try:
        import PyInstaller
        print(f"✅ PyInstaller 已安装 (版本: {PyInstaller.__version__})")
    except ImportError:
        print("❌ PyInstaller 未安装")
        print("请运行: pip install pyinstaller")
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
            if package_name == 'Pillow':
                print("请运行: pip install Pillow")
            elif package_name == 'matplotlib':
                print("请运行: pip install matplotlib")
            elif package_name == 'numpy':
                print("请运行: pip install numpy")
            return False
    
    return True

def check_icon_file(root_dir):
    """检查图标文件"""
    print("\n🔍 检查图标文件...")
    
    # 图标文件路径
    icon_file = root_dir / "icon.ico"
    
    if icon_file.exists():
        print(f"✅ 找到图标文件: {icon_file}")
        
        # 检查文件大小
        file_size = icon_file.stat().st_size
        print(f"📏 图标文件大小: {file_size / 1024:.2f} KB")
        
        # 检查文件修改时间
        mtime = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(icon_file.stat().st_mtime))
        print(f"📅 图标最后修改: {mtime}")
        
        # 验证图标文件有效性
        try:
            from PIL import Image
            img = Image.open(icon_file)
            print(f"🎨 图标格式: {img.format}, 尺寸: {img.size}")
            if hasattr(img, 'n_frames') and img.n_frames > 1:
                print(f"🔄 图标包含 {img.n_frames} 帧（动态图标）")
            img.close()
        except ImportError:
            print("⚠️  无法验证图标格式（需要PIL库）")
        except Exception as e:
            print(f"⚠️  图标文件可能损坏: {e}")
            print("建议: 重新准备有效的ICO图标文件")
            return None
        
        return icon_file
    else:
        print("❌ 未找到图标文件: icon.ico")
        print("\n💡 请将图标文件放在项目根目录并命名为 'icon.ico'")
        print("💡 图标文件要求:")
        print("  1. 格式必须是 .ico")
        print("  2. 建议尺寸包含: 256x256, 128x128, 64x64, 32x32, 16x16")
        print("  3. 可以使用在线转换工具将PNG转换为ICO格式")
        return None

def clean_temp_files(root_dir):
    """只清理临时文件，不删除输出目录"""
    print("\n🧹 清理临时文件...")
    
    files_removed = []
    
    # 1. 清理 build 目录（临时文件）
    build_dir = root_dir / "build"
    if build_dir.exists():
        shutil.rmtree(build_dir)
        files_removed.append("build目录")
    
    # 2. 清理 spec 文件
    spec_files = [
        root_dir / "智慧社区信息管理系统.spec",
        root_dir / "main.spec",  # 可能存在的其他spec文件
    ]
    
    for spec_file in spec_files:
        if spec_file.exists():
            spec_file.unlink()
            files_removed.append(f"spec文件: {spec_file.name}")
    
    # 3. 清理 __pycache__ 目录
    for pycache in root_dir.rglob("__pycache__"):
        shutil.rmtree(pycache)
    
    # 4. 清理 .pyc 文件
    for pyc_file in root_dir.rglob("*.pyc"):
        pyc_file.unlink()
    
    if files_removed:
        print("✅ 已清理以下临时文件:")
        for item in set(files_removed):
            print(f"  - {item}")
    else:
        print("✅ 没有需要清理的临时文件")

def clean_old_output_if_needed(root_dir):
    """如果需要，清理旧的输出目录（打包前询问）"""
    dist_dir = root_dir / "智慧社区信息管理系统"
    
    if dist_dir.exists():
        print(f"\n⚠️  发现旧的输出目录: {dist_dir}")
        print(f"📏 目录大小: {get_dir_size(dist_dir) / (1024*1024):.2f} MB")
        
        # 显示目录内容
        print("📁 目录内容:")
        for item in dist_dir.iterdir():
            if item.is_file():
                print(f"  📄 {item.name} ({item.stat().st_size / 1024:.1f} KB)")
            else:
                print(f"  📁 {item.name}/")
        
        # 询问用户是否清理
        choice = input("\n是否删除旧的输出目录？(y/N): ").strip().lower()
        if choice == 'y':
            try:
                shutil.rmtree(dist_dir)
                print("✅ 已删除旧的输出目录")
            except Exception as e:
                print(f"❌ 删除失败: {e}")
        else:
            print("✅ 保留旧的输出目录")
            # 询问是否覆盖
            choice2 = input("是否覆盖旧文件？(y/N): ").strip().lower()
            if choice2 != 'y':
                # 重命名旧目录
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                new_name = f"智慧社区信息管理系统_备份_{timestamp}"
                try:
                    dist_dir.rename(root_dir / new_name)
                    print(f"✅ 已将旧目录重命名为: {new_name}")
                except Exception as e:
                    print(f"❌ 重命名失败: {e}")
                    sys.exit(1)

def get_dir_size(path):
    """获取目录大小"""
    total = 0
    for entry in os.scandir(path):
        if entry.is_file():
            total += entry.stat().st_size
        elif entry.is_dir():
            total += get_dir_size(entry.path)
    return total

def package_system():
    """打包智慧社区系统为 Windows exe 文件"""
    
    # 1. 项目根目录
    root_dir = Path(__file__).parent
    print(f"\n📁 项目根目录: {root_dir}")
    
    # 2. 检查并处理旧的输出目录
    clean_old_output_if_needed(root_dir)
    
    # 3. 切换到项目目录
    os.chdir(root_dir)
    
    # 4. 主程序入口
    main_script = root_dir / "main.py"
    
    if not main_script.exists():
        raise FileNotFoundError(f"❌ 主程序入口不存在: {main_script}")
    
    print(f"✅ 找到主程序: {main_script}")
    
    # 5. 检查图标文件
    icon_file = check_icon_file(root_dir)
    if not icon_file:
        print("\n⚠️  警告: 将继续打包，但不会添加自定义图标")
        print("💡 提示: 您可以在打包完成后，手动为exe文件添加图标")
        use_icon = False
    else:
        use_icon = True
    
    # 6. 数据库文件路径
    db_src = root_dir / "data" / "smart_community.db"
    config_dir = root_dir / "config"
    
    if not db_src.exists():
        print(f"⚠️  警告: 数据库文件不存在: {db_src}")
        print("建议: 请先运行系统生成数据库文件")
    
    # 7. 输出目录
    dist_dir = root_dir / "智慧社区信息管理系统"
    
    # 创建输出目录
    dist_dir.mkdir(exist_ok=True)
    
    # 8. 备份目录
    backup_dir = root_dir / "backup"
    
    print("\n🔄 正在准备打包...")
    
    # 9. PyInstaller 打包命令
    cmd = [
        "pyinstaller",
        "--onefile",            # 打包成单个exe文件
        "--windowed",           # 窗口程序，不显示控制台
        "--name", "智慧社区信息管理系统",
        "--distpath", str(dist_dir),
        "--workpath", str(root_dir / "build"),
        "--specpath", str(root_dir),
        
        # 优化选项
        "--clean",              # 清理临时文件
        "--noupx",              # 不使用UPX压缩（避免杀毒软件误报）
    ]
    
    # 添加图标参数
    if use_icon:
        cmd.extend(["--icon", str(icon_file)])
        print(f"🎨 将使用图标: {icon_file.name}")
    
    # 添加数据文件
    cmd.extend([
        "--add-data", f"{db_src};data",
        "--add-data", f"{config_dir};config",
        "--add-data", f"{backup_dir};backup",
        "--add-data", f"{root_dir / 'src'};src",
    ])
    
    # 隐藏导入（解决模块找不到问题）
    hidden_imports = [
        # tkinter 相关
        "tkinter", "tkinter.ttk", "tkinter.filedialog",
        "tkinter.messagebox", "tkinter.simpledialog",
        
        # 项目模块
        "src", "src.controller", "src.core", "src.view", "src.model",
        
        # 图形相关
        "matplotlib", "matplotlib.backends.backend_tkagg",
        "matplotlib.pyplot", "matplotlib.figure",
        "PIL", "PIL.Image", "PIL.ImageTk", "PIL._tkinter_finder",
        "numpy",
        
        # 其他
        "sqlite3", "json", "pathlib", "sys", "os", "datetime",
        "collections", "re", "io", "base64", "hashlib",
    ]
    
    for imp in hidden_imports:
        cmd.extend(["--hidden-import", imp])
    
    # 收集所有子模块
    cmd.extend([
        "--collect-all", "tkinter",
        "--collect-all", "matplotlib",
        "--collect-all", "PIL",
        "--collect-all", "src",
    ])
    
    # 主程序文件
    cmd.append(str(main_script))
    
    # 显示命令（简化版本）
    print(f"\n📦 打包命令: pyinstaller ... {'--icon ' + icon_file.name if use_icon else ''}")
    print("🕐 预计耗时: 2-5分钟，请耐心等待...")
    
    try:
        print("\n🚀 开始打包...")
        start_time = time.time()
        
        # 执行打包命令
        result = subprocess.run(
            cmd, 
            check=True, 
            capture_output=True, 
            text=True, 
            encoding='utf-8',
            shell=True  # 在Windows上使用shell
        )
        
        end_time = time.time()
        elapsed = end_time - start_time
        print(f"✅ 打包完成! 耗时: {elapsed:.1f}秒")
        
    except subprocess.CalledProcessError as e:
        print(f"\n❌ 打包失败!")
        print(f"错误代码: {e.returncode}")
        
        if e.stderr:
            print(f"\n错误信息:")
            print("-" * 50)
            print(e.stderr[:500])  # 只显示前500字符
            if len(e.stderr) > 500:
                print("... (更多错误信息)")
        
        if e.stdout:
            print(f"\n输出信息:")
            print("-" * 50)
            print(e.stdout[:500])  # 只显示前500字符
        
        return False
    except Exception as e:
        print(f"\n❌ 打包过程出错: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # 10. 验证打包结果
    exe_file = dist_dir / "智慧社区信息管理系统.exe"
    if exe_file.exists():
        print(f"\n🎉 打包成功!")
        print(f"📄 EXE 文件: {exe_file}")
        print(f"📏 文件大小: {exe_file.stat().st_size / (1024*1024):.2f} MB")
        
        # 11. 复制运行时文件
        copy_runtime_files(root_dir, dist_dir)
        
        # 12. 复制图标文件到输出目录
        if use_icon:
            icon_dst = dist_dir / "icon.ico"
            shutil.copy2(icon_file, icon_dst)
            print(f"📋 图标已复制: {icon_dst}")
        
        # 13. 显示最终信息
        show_final_info(dist_dir, exe_file, use_icon)
        return True
    else:
        print("\n❌ 打包失败：未生成 EXE 文件")
        return False

def copy_runtime_files(root_dir, dist_dir):
    """复制运行时必要的文件"""
    print("\n📋 复制运行时文件...")
    
    # 确保目标目录存在
    (dist_dir / "data").mkdir(exist_ok=True)
    (dist_dir / "config").mkdir(exist_ok=True)
    (dist_dir / "backup").mkdir(exist_ok=True)
    
    files_copied = []
    
    # 复制数据库文件
    db_src = root_dir / "data" / "smart_community.db"
    db_dst = dist_dir / "data" / "smart_community.db"
    if db_src.exists():
        shutil.copy2(db_src, db_dst)
        files_copied.append(f"数据库: {db_dst.name}")
    else:
        print("⚠️  警告: 数据库文件不存在，程序首次运行时会自动创建")
        # 创建空目录
        (dist_dir / "data").mkdir(exist_ok=True)
    
    # 复制配置文件
    config_src = root_dir / "config"
    config_dst = dist_dir / "config"
    if config_src.exists():
        if config_dst.exists():
            shutil.rmtree(config_dst)
        shutil.copytree(config_src, config_dst)
        files_copied.append(f"配置文件: config目录")
    else:
        # 创建空的config目录
        (dist_dir / "config").mkdir(exist_ok=True)
    
    # 复制备份目录（如果存在）
    backup_src = root_dir / "backup"
    backup_dst = dist_dir / "backup"
    if backup_src.exists() and any(backup_src.iterdir()):
        if backup_dst.exists():
            shutil.rmtree(backup_dst)
        shutil.copytree(backup_src, backup_dst)
        files_copied.append(f"备份文件: backup目录")
    else:
        # 创建空的backup目录
        (dist_dir / "backup").mkdir(exist_ok=True)
    
    # 复制源文件目录（如果有）
    src_dir = root_dir / "src"
    if src_dir.exists():
        src_dst = dist_dir / "src"
        if src_dst.exists():
            shutil.rmtree(src_dst)
        shutil.copytree(src_dir, src_dst)
        files_copied.append(f"源代码: src目录")
    
    if files_copied:
        print("✅ 已复制以下文件:")
        for item in files_copied:
            print(f"  - {item}")
    else:
        print("✅ 运行时文件已就绪")

def show_final_info(dist_dir, exe_file, has_icon):
    """显示最终信息"""
    print("\n" + "="*60)
    print("🎊 打包完成!")
    print("="*60)
    print(f"📁 输出目录: {dist_dir}")
    print(f"🖥️  主程序: {exe_file.name}")
    
    # 显示目录内容
    print("\n📂 输出目录结构:")
    for item in sorted(dist_dir.iterdir()):
        if item.is_file():
            size = item.stat().st_size
            if size > 1024*1024:
                size_str = f"{size/(1024*1024):.1f} MB"
            elif size > 1024:
                size_str = f"{size/1024:.1f} KB"
            else:
                size_str = f"{size} B"
            print(f"  📄 {item.name} ({size_str})")
        else:
            item_count = len(list(item.iterdir()))
            print(f"  📁 {item.name}/ ({item_count}个项)")
    
    if has_icon:
        print(f"\n🎨 图标: 已添加自定义图标")
        print(f"💡 如果图标未更新，请运行 clear_icon_cache.bat")
    else:
        print(f"\n🎨 图标: 使用默认图标")
    
    print("\n📋 使用说明:")
    print("  1. 双击 '智慧社区信息管理系统.exe' 运行程序")
    print("  2. 默认管理员账号: admin / Admin123")
    print("  3. 所有数据将保存在程序同一目录下")
    print("  4. 如需重新安装，请备份整个 '智慧社区信息管理系统' 目录")
    
    print("\n⚠️  注意事项:")
    print("  1. 首次运行时，杀毒软件可能会警告，请选择允许")
    print("  2. 确保程序目录有写入权限")
    print("  3. 不要将程序放在系统目录或需要管理员权限的目录")
    
    if not has_icon:
        print("\n💡 添加图标方法:")
        print("  1. 准备一个 256x256 像素的 PNG 图片")
        print("  2. 使用在线工具转换为 ICO 格式")
        print("  3. 将 icon.ico 放在项目根目录")
        print("  4. 重新运行此打包脚本")
    
    print("="*60)

def create_icon_cache_cleaner():
    """创建图标缓存清理脚本"""
    root_dir = Path(__file__).parent
    bat_file = root_dir / "clear_icon_cache.bat"
    
    bat_content = '''@echo off
chcp 65001 >nul
echo.
echo ========================================
echo    Windows图标缓存清理工具
echo ========================================
echo.
echo 正在清理图标缓存，请稍候...
echo.

REM 以管理员权限运行
NET SESSION >nul 2>&1
if %errorLevel% neq 0 (
    echo 请求管理员权限...
    echo Set UAC = CreateObject^("Shell.Application"^) > "%temp%\\getadmin.vbs"
    echo UAC.ShellExecute "%~s0", "", "", "runas", 1 >> "%temp%\\getadmin.vbs"
    "%temp%\\getadmin.vbs"
    del "%temp%\\getadmin.vbs"
    exit /B
)

echo [1/4] 停止 Explorer 进程...
taskkill /f /im explorer.exe >nul 2>&1
timeout /t 2 /nobreak >nul

echo [2/4] 删除图标缓存文件...
del /f /q "%localappdata%\\IconCache.db" >nul 2>&1
del /f /q "%localappdata%\\Microsoft\\Windows\\Explorer\\iconcache*.db" >nul 2>&1
del /f /q "%localappdata%\\Microsoft\\Windows\\Explorer\\thumbcache*.db" >nul 2>&1

echo [3/4] 清理注册表图标缓存...
reg delete "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\ShellIconOverlayIdentifiers" /f >nul 2>&1
reg delete "HKCU\\Control Panel\\Desktop\\WindowMetrics" /v "Shell Icon BPP" /f >nul 2>&1
reg delete "HKCU\\Control Panel\\Desktop\\WindowMetrics" /v "Shell Icon Size" /f >nul 2>&1

echo [4/4] 重启 Explorer...
start explorer.exe >nul 2>&1
timeout /t 3 /nobreak >nul

echo.
echo ✅ 图标缓存清理完成!
echo.
echo 请重新打开文件夹查看新图标效果。
echo.
echo 按任意键退出...
pause >nul
'''
    
    with open(bat_file, 'w', encoding='utf-8') as f:
        f.write(bat_content)
    
    print(f"✅ 已创建图标缓存清理工具: {bat_file}")
    return bat_file

def open_output_directory(dist_dir):
    """打开输出目录"""
    if dist_dir.exists():
        try:
            if sys.platform == "win32":
                os.startfile(dist_dir)
            elif sys.platform == "darwin":
                subprocess.run(["open", dist_dir])
            else:
                subprocess.run(["xdg-open", dist_dir])
            print(f"📂 已打开输出目录")
        except Exception as e:
            print(f"⚠️  无法自动打开目录: {e}")
            print(f"📂 请手动打开: {dist_dir}")
    else:
        print(f"❌ 输出目录不存在: {dist_dir}")

if __name__ == "__main__":
    print("=" * 60)
    print("智慧社区信息管理系统 - 打包工具")
    print("=" * 60)
    
    # 检查环境
    if not check_environment():
        print("\n❌ 环境检查失败，请先安装必要的依赖包")
        sys.exit(1)
    
    # 清理临时文件（打包前）
    clean_temp_files(Path(__file__).parent)
    
    # 创建图标缓存清理工具
    create_icon_cache_cleaner()
    
    # 执行打包
    print("\n" + "=" * 60)
    print("开始打包智慧社区信息管理系统")
    print("=" * 60)
    
    success = False
    try:
        success = package_system()
    except KeyboardInterrupt:
        print("\n\n❌ 打包被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 打包过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    # 清理临时文件（打包后）
    clean_temp_files(Path(__file__).parent)
    
    if success:
        dist_dir = Path(__file__).parent / "智慧社区信息管理系统"
        print("\n" + "🎉" * 30)
        print("所有操作完成!")
        print(f"📦 打包结果位于: '{dist_dir.name}' 文件夹")
        print("\n💡 提示:")
        print("  1. 如果exe图标没有更新，请运行 'clear_icon_cache.bat'")
        print("  2. 然后将程序复制到需要的位置使用")
        print("  3. 首次运行时请以管理员身份运行（如果需要访问系统资源）")
        print("🎉" * 30)
        
        # 自动打开输出目录
        open_output_directory(dist_dir)
    else:
        print("\n💥 打包失败!")
        print("请检查错误信息，解决问题后重新运行")
        sys.exit(1)