import tkinter as tk
from tkinter import messagebox
import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, project_root)

from src.view.auth_view import LoginView
from src.core.auth_management.auth_crud import validate_login
from src.core.auth_management.auth_models import UserRole

class AuthController:
    """登录控制器"""
    
    def __init__(self, root: tk.Tk, main_controller):
        print("🔐 登录控制器初始化...")
        self.root = root
        self.main_controller = main_controller
        
        try:
            # 直接创建并显示登录窗口
            self.login_view = LoginView(root)
            self.login_view.set_login_callback(self._validate_login)
            
            print("✅ 登录界面创建成功")
            
        except Exception as e:
            print(f"❌ 登录界面创建失败: {e}")
            messagebox.showerror("系统错误", f"无法创建登录界面: {e}")
            self.root.destroy()

    def _validate_login(self, username: str, password: str):
        """验证登录"""
        print(f"🔑 尝试登录: 用户名={username}")
        
        try:
            user_auth = validate_login(username, password)
            if not user_auth:
                print("❌ 登录失败: 用户名或密码错误")
                messagebox.showerror("登录失败", 
                    "用户名或密码错误\n\n默认账号：\n管理员：admin/Admin123")
                return

            # 登录成功
            print(f"✅ 登录成功: {user_auth.username}, 角色: {user_auth.role.desc}")
            role_desc = "管理员（可操作所有功能）" if user_auth.role == UserRole.ADMIN else "普通居民（可使用基础功能）"
            messagebox.showinfo("登录成功", 
                f"欢迎 {user_auth.username}！\n当前角色：{role_desc}")

            # 传递用户信息给主控制器
            self.main_controller.on_login_success(user_auth)
            
            # 关闭登录窗口
            self.login_view.destroy()
            print("🔒 登录窗口已关闭")
            
        except Exception as e:
            print(f"❌ 登录过程出错: {e}")
            messagebox.showerror("登录异常", f"登录过程出错：{str(e)}")