import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import StringVar
from typing import Optional, Callable
import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, project_root)

from src.core.auth_management.auth_models import UserRole

class LoginView(tk.Toplevel):
    """登录界面"""
    
    def __init__(self, parent: tk.Tk):
        super().__init__(parent)
        self.title("智慧社区系统 - 登录")
        self.geometry("400x550")
        self.resizable(False, False)

        print("🖼️ 登录界面初始化...")

        # 登录结果和回调
        self.login_callback: Optional[Callable] = None

        # 定义颜色方案（与首页保持一致）
        self.colors = {
            'primary': '#2c3e50',
            'secondary': '#3498db',
            'accent': '#e74c3c',
            'success': '#27ae60',
            'warning': '#f39c12',
            'light_bg': '#f0f2f5',
            'card_bg': '#ffffff',
            'text_primary': '#2c3e50',
            'text_secondary': '#6c757d',
            'border': '#dee2e6'
        }

        # 配置窗口背景
        self.configure(bg=self.colors['light_bg'])

        # 创建界面
        self._create_widgets()
        self._center_window()
        
        # 设置窗口行为
        self.transient(parent)
        self.grab_set()
        self.focus_set()
        
        # 绑定窗口关闭事件
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        
        print("✅ 登录界面初始化完成")

    def _create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = tk.Frame(self, bg=self.colors['light_bg'], padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 标题区域
        title_frame = tk.Frame(main_frame, bg=self.colors['primary'], pady=10, padx=15)
        title_frame.pack(fill='x', pady=(0, 20))

        title_label = tk.Label(
            title_frame, 
            text="智慧社区信息管理系统",
            font=('Microsoft YaHei', 16, 'bold'),
            bg=self.colors['primary'],
            fg='white',
            justify=tk.LEFT
        )
        title_label.pack(anchor='w')

        # 添加开发者信息
        developer_label = tk.Label(
            title_frame,
            text="开发者：黄顺欣",
            font=('Microsoft YaHei', 10),
            bg=self.colors['primary'],
            fg='#e6f7ff',
            justify=tk.LEFT
        )
        developer_label.pack(anchor='w', pady=(5, 0))

        # 登录表单容器
        form_frame = tk.Frame(main_frame, bg='white', relief='raised', bd=1, padx=20, pady=20)
        form_frame.pack(fill='both', expand=True)

        # 表单标题
        form_title = tk.Label(
            form_frame,
            text="用户登录",
            font=('Microsoft YaHei', 14, 'bold'),
            bg='white',
            fg=self.colors['text_primary']
        )
        form_title.pack(anchor='w', pady=(0, 20))

        # 用户名输入
        username_frame = tk.Frame(form_frame, bg='white')
        username_frame.pack(fill='x', pady=(0, 15))

        username_label = tk.Label(
            username_frame,
            text="用户名：",
            font=('Microsoft YaHei', 11),
            bg='white',
            fg=self.colors['text_primary'],
            width=10,
            anchor='w'
        )
        username_label.pack(side=tk.LEFT)

        self.username_var = StringVar(value="admin")
        self.username_entry = tk.Entry(
            username_frame,
            textvariable=self.username_var,
            font=('Microsoft YaHei', 11),
            bg=self.colors['card_bg'],
            fg=self.colors['text_primary'],
            relief='solid',
            bd=1,
            width=25
        )
        self.username_entry.pack(side=tk.LEFT, padx=(5, 0))
        self.username_entry.focus_set()

        # 密码输入
        password_frame = tk.Frame(form_frame, bg='white')
        password_frame.pack(fill='x', pady=(0, 20))

        password_label = tk.Label(
            password_frame,
            text="密　码：",
            font=('Microsoft YaHei', 11),
            bg='white',
            fg=self.colors['text_primary'],
            width=10,
            anchor='w'
        )
        password_label.pack(side=tk.LEFT)

        self.password_var = StringVar(value="Admin123")
        self.password_entry = tk.Entry(
            password_frame,
            textvariable=self.password_var,
            font=('Microsoft YaHei', 11),
            bg=self.colors['card_bg'],
            fg=self.colors['text_primary'],
            relief='solid',
            bd=1,
            show="*",
            width=25
        )
        self.password_entry.pack(side=tk.LEFT, padx=(5, 0))

        # 按钮区域
        button_frame = tk.Frame(form_frame, bg='white', pady=10)
        button_frame.pack(fill='x')

        # 登录按钮
        self.login_btn = tk.Button(
            button_frame,
            text="登录系统",
            font=('Microsoft YaHei', 11, 'bold'),
            bg=self.colors['secondary'],
            fg='white',
            relief='raised',
            bd=2,
            cursor='hand2',
            command=self._handle_login,
            width=12,
            height=1
        )
        self.login_btn.pack(side=tk.LEFT, padx=(0, 15))

        # 退出按钮
        self.cancel_btn = tk.Button(
            button_frame,
            text="退出系统",
            font=('Microsoft YaHei', 11),
            bg='#95a5a6',
            fg='white',
            relief='raised',
            bd=2,
            cursor='hand2',
            command=self._on_close,
            width=12,
            height=1
        )
        self.cancel_btn.pack(side=tk.LEFT)

        # 提示信息区域
        tip_frame = tk.Frame(main_frame, bg='#f8f9fa', relief='solid', bd=1, padx=15, pady=12)
        tip_frame.pack(fill='x', pady=(15, 0))

        # 提示信息标题
        tip_title = tk.Label(
            tip_frame,
            text="💡 系统测试账号信息：",
            font=('Microsoft YaHei', 9, 'bold'),
            bg='#f8f9fa',
            fg=self.colors['text_primary'],
            justify=tk.LEFT
        )
        tip_title.pack(anchor='w', pady=(0, 5))

        # 创建提示信息的框架用于左对齐
        tip_content_frame = tk.Frame(tip_frame, bg='#f8f9fa')
        tip_content_frame.pack(fill='x', pady=(0, 5))

        # 测试居民账户信息 - 使用只读Entry
        test_account_frame = tk.Frame(tip_content_frame, bg='#f8f9fa')
        test_account_frame.pack(fill='x', pady=2)

        test_account_label = tk.Label(
            test_account_frame,
            text="测试居民账户：",
            font=('Microsoft YaHei', 9),
            bg='#f8f9fa',
            fg=self.colors['text_primary'],
            width=12,
            anchor='w'
        )
        test_account_label.pack(side=tk.LEFT)

        test_account_entry = tk.Entry(
            test_account_frame,
            font=('Microsoft YaHei', 9),
            bg='#f8f9fa',  # 背景色与父容器一致
            fg=self.colors['text_secondary'],
            relief='flat',  # 改为扁平边框
            bd=1,
            state='readonly',
            width=25,
            readonlybackground='#f8f9fa'  # 设置只读状态的背景色
        )
        # 注意：需要先设置为normal状态插入文本，再设置为readonly
        test_account_entry.config(state='normal')
        test_account_entry.insert(0, "user_6789 / User6789")
        test_account_entry.config(state='readonly')
        test_account_entry.pack(side=tk.LEFT, padx=(5, 0))

        # 默认居民账户信息 - 使用只读Entry
        default_account_frame = tk.Frame(tip_content_frame, bg='#f8f9fa')
        default_account_frame.pack(fill='x', pady=2)

        default_account_label = tk.Label(
            default_account_frame,
            text="默认居民账户：",
            font=('Microsoft YaHei', 9),
            bg='#f8f9fa',
            fg=self.colors['text_primary'],
            width=12,
            anchor='w'
        )
        default_account_label.pack(side=tk.LEFT)

        default_account_entry = tk.Entry(
            default_account_frame,
            font=('Microsoft YaHei', 9),
            bg='#f8f9fa',
            fg=self.colors['text_secondary'],
            relief='flat',
            bd=1,
            state='readonly',
            width=25,
            readonlybackground='#f8f9fa'
        )
        default_account_entry.config(state='normal')
        default_account_entry.insert(0, "身份证号 / 身份证后六位")
        default_account_entry.config(state='readonly')
        default_account_entry.pack(side=tk.LEFT, padx=(5, 0))

        # 管理员账户信息 - 使用只读Entry
        admin_account_frame = tk.Frame(tip_content_frame, bg='#f8f9fa')
        admin_account_frame.pack(fill='x', pady=2)

        admin_account_label = tk.Label(
            admin_account_frame,
            text="管理员账户：",
            font=('Microsoft YaHei', 9),
            bg='#f8f9fa',
            fg=self.colors['text_primary'],
            width=12,
            anchor='w'
        )
        admin_account_label.pack(side=tk.LEFT)

        admin_account_entry = tk.Entry(
            admin_account_frame,
            font=('Microsoft YaHei', 9),
            bg='#f8f9fa',
            fg=self.colors['text_secondary'],
            relief='flat',
            bd=1,
            state='readonly',
            width=25,
            readonlybackground='#f8f9fa'
        )
        admin_account_entry.config(state='normal')
        admin_account_entry.insert(0, "admin / Admin123")
        admin_account_entry.config(state='readonly')
        admin_account_entry.pack(side=tk.LEFT, padx=(5, 0))

        # 绑定回车键
        self.username_entry.bind('<Return>', lambda e: self._handle_login())
        self.password_entry.bind('<Return>', lambda e: self._handle_login())

        # 添加悬停效果
        self._add_hover_effects()

    def _add_hover_effects(self):
        """为按钮添加悬停效果（与首页一致）"""
        def on_enter_login(e):
            self.login_btn.config(bg='#2980b9')
            
        def on_leave_login(e):
            self.login_btn.config(bg=self.colors['secondary'])
            
        def on_enter_cancel(e):
            self.cancel_btn.config(bg='#7f8c8d')
            
        def on_leave_cancel(e):
            self.cancel_btn.config(bg='#95a5a6')
            
        self.login_btn.bind("<Enter>", on_enter_login)
        self.login_btn.bind("<Leave>", on_leave_login)
        self.cancel_btn.bind("<Enter>", on_enter_cancel)
        self.cancel_btn.bind("<Leave>", on_leave_cancel)

    def _center_window(self):
        """窗口居中显示"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'+{x}+{y}')

    def _on_close(self):
        """关闭窗口事件"""
        print("🚪 用户关闭登录窗口")
        self.master.quit()  # 退出应用程序

    def set_login_callback(self, callback: Callable):
        """设置登录回调函数"""
        self.login_callback = callback

    def _handle_login(self):
        """处理登录"""
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()

        if not username or not password:
            messagebox.warning(self, "输入错误", "用户名和密码不能为空")
            self.username_entry.focus_set()
            return

        if self.login_callback:
            print(f"📨 调用登录回调: {username}")
            self.login_callback(username, password)