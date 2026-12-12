#mian.py
import tkinter as tk
import sys
import os

# 添加项目根目录到 Python 路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from src.controller.main_controller import MainController

if __name__ == "__main__":
    print("🚀 启动智慧社区信息管理系统...")
    root = tk.Tk()
    print("✅ Tkinter 根窗口创建成功")
    
    try:
        controller = MainController(root)
        print("✅ 主控制器初始化成功")
        root.mainloop()
        print("🔚 系统正常退出")
    except Exception as e:
        print(f"❌ 系统启动失败: {e}")
        import traceback
        traceback.print_exc()