# src/controller/main_controller.py
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, project_root)

from src.controller.resident_controller import ResidentController
from src.controller.repair_controller import RepairController
from src.controller.announcement_controller import AnnouncementController
from src.controller.statistic_controller import StatisticController
from src.controller.activity_controller import ActivityController
from src.controller.auth_controller import AuthController
from src.core.activity_management.activity_crud import update_activity_table_structure
from src.view.home_page_view import HomePageView
from src.view.resident_profile_view import ResidentProfileView 

class MainController:
    """主控制器 - 管理整个应用程序"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("智慧社区信息管理系统")
        self.root.geometry("1200x700")
        
        print("🎯 主控制器开始初始化...")
        
        # 当前用户角色
        self.current_role = None
        self.current_user = None
        
        # 新增：当前登录的居民信息（如果是居民角色）
        self.current_resident_info = None
        
        # 存储功能模块控制器
        self.controllers = {}
        
        # 当前显示的功能模块
        self.current_module = None

        # 初始化导航栏框架
        self.nav_frame = None
        
        # 初始化数据库和权限系统
        self._initialize_system()
        
        # 显示登录界面
        self._show_login()
        
        print("✅ 主控制器初始化完成，等待用户登录...")
    
    def _initialize_system(self):
        """初始化系统"""
        try:
            print("🔄 正在初始化系统...")
            
            # 更新数据库表结构
            update_activity_table_structure()
            
            # 初始化权限系统
            from src.core.auth_management.auth_schema import initialize_auth_system
            initialize_auth_system()
            
            print("✅ 系统初始化完成")
        except Exception as e:
            print(f"⚠️ 系统初始化警告: {e}")
    
    def _show_login(self):
        """显示登录界面"""
        print("🔐 正在显示登录界面...")
        
        # 直接创建登录控制器
        try:
            self.auth_controller = AuthController(self.root, self)
            print("✅ 登录控制器创建成功")
        except Exception as e:
            print(f"❌ 登录控制器创建失败: {e}")
            # 如果登录控制器创建失败，显示错误并退出
            messagebox.showerror("系统错误", f"无法启动登录界面: {e}")
            self.root.destroy()
    
    def on_login_success(self, user_auth):
        """登录成功回调"""
        print(f"🎉 用户登录成功: {user_auth.username}")
        
        self.current_user = user_auth
        self.current_role = user_auth.role.value
        
        # 新增：如果是居民角色，获取居民信息
        if self.current_role == "resident":
            self._load_resident_info(user_auth.username)
        
        # 清除可能存在的旧界面
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # 创建主界面
        self._create_main_view()
        
        # 设置权限控制
        self._apply_permissions()
        
        print(f"✅ 用户 {user_auth.username} 登录成功，角色: {user_auth.role.desc}")
    
    def _create_main_view(self):
        """创建主界面 - 只显示首页"""
        print("🖼️ 正在创建主界面...")
        
        # 清除可能存在的旧界面
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # 创建主框架
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建顶部导航栏
        self._create_navigation_bar()
        
        # 创建内容区域
        self.content_frame = ttk.Frame(self.main_frame)
        self.content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(5, 10))
        
        # 初始化首页
        self._show_home_page()
        
        print("✅ 主界面创建完成")
    
    def _create_navigation_bar(self):
        """创建顶部导航栏"""
        # 创建导航栏框架
        self.nav_frame = ttk.Frame(self.main_frame, relief=tk.RAISED, borderwidth=1)
        self.nav_frame.pack(fill=tk.X, side=tk.TOP, padx=10, pady=5)
        
        # 首页按钮
        home_btn = ttk.Button(self.nav_frame, text="🏠 首页", 
                            command=self._show_home_page,
                            width=10)
        home_btn.pack(side=tk.LEFT, padx=(0, 20))
        
        if self.current_role == "admin":
            backup_btn = ttk.Button(self.nav_frame, text="💾 数据备份", 
                                command=self._show_backup_view,
                                width=10)
            backup_btn.pack(side=tk.LEFT, padx=(0, 20))

        # 右侧的用户信息和退出按钮
        user_frame = ttk.Frame(self.nav_frame)
        user_frame.pack(side=tk.RIGHT)
        
        user_info = f"{self.current_user.username} ({self.current_user.role.desc})"
        user_label = ttk.Label(user_frame, text=user_info)
        user_label.pack(side=tk.LEFT, padx=(20, 10))
        
        logout_btn = ttk.Button(user_frame, text="退出登录", 
                              command=self._logout, width=10)
        logout_btn.pack(side=tk.LEFT)
    
    def _show_home_page(self):
        """显示首页"""
        print("🏠 正在显示首页...")
        
        # 清除当前内容
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # 更新导航栏按钮状态（可选）
        self._update_nav_button_state('home')
        
        # 创建首页控制器
        try:
            self.home_controller = HomePageView(self.content_frame, self)
            self.home_controller.pack(fill=tk.BOTH, expand=True)
            self.current_module = 'home'
            print("✅ 首页显示成功")
        except Exception as e:
            print(f"❌ 首页显示失败: {e}")
            messagebox.showerror("系统错误", f"无法加载首页: {e}")
    
    def _show_backup_view(self):
        """显示数据备份恢复界面"""
        print("💾 正在打开数据备份界面...")
        
        # 权限验证
        if self.current_role != "admin":
            messagebox.showwarning("权限不足", "仅管理员可以使用数据备份功能")
            return
        
        try:
            # 从新的备份视图文件导入
            from src.view.backup_view import BackupView
            
            # 创建备份窗口，传入用户角色
            backup_window = BackupView(self.root, self.current_role)
            
            # 设置窗口属性
            backup_window.title("数据备份与恢复")
            backup_window.geometry("600x400")
            
            # 模态窗口，防止操作其他窗口
            backup_window.transient(self.root)
            backup_window.grab_set()
            
            # 等待窗口关闭
            self.root.wait_window(backup_window)
            
            print("✅ 数据备份界面已关闭")
            
        except ImportError as e:
            print(f"❌ 导入备份模块失败: {e}")
            # 备选方案：尝试从home_page_view导入
            try:
                from src.view import home_page_view
                backup_window = home_page_view.BackupView(self.root, self.current_role)
                backup_window.transient(self.root)
                backup_window.grab_set()
                self.root.wait_window(backup_window)
            except Exception as e2:
                messagebox.showerror("错误", f"无法加载备份功能: {str(e2)}")
        except Exception as e:
            print(f"❌ 打开备份界面失败: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("错误", f"无法打开备份界面: {str(e)}")

    def show_resident_management(self):
        """显示居民管理模块"""
        print("👥 正在显示居民管理模块...")
        self._show_module('resident', ResidentController, "居民信息管理")
    
    def show_repair_management(self):
        """显示报修管理模块"""
        print("🔧 正在显示报修管理模块...")
        self._show_module('repair', RepairController, "报修管理")
    
    def show_announcement_management(self):
        """显示公告管理模块"""
        print("📢 正在显示公告管理模块...")
        self._show_module('announcement', AnnouncementController, "公告管理")
    
    def show_activity_management(self):
        """显示活动管理模块"""
        print("🎯 正在显示活动管理模块...")
        
        # 清除当前内容
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # 更新导航栏按钮状态
        self._update_nav_button_state('activity')
        
        # 创建模块标题
        title_frame = ttk.Frame(self.content_frame)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 根据角色显示不同标题
        if self.current_role == "resident":
            title_text = "🎯 活动报名"
        else:
            title_text = "🎯 活动管理"
        
        title_label = ttk.Label(title_frame, text=title_text, 
                            font=("Microsoft YaHei", 16, "bold"))
        title_label.pack(anchor=tk.W)
        
        # 创建分隔线
        separator = ttk.Separator(self.content_frame, orient='horizontal')
        separator.pack(fill=tk.X, pady=(0, 10))
        
        # 创建模块内容区域
        module_frame = ttk.Frame(self.content_frame)
        module_frame.pack(fill=tk.BOTH, expand=True)
        
        try:
            # 创建活动控制器，传入主控制器引用
            controller = ActivityController(module_frame, self)
            self.controllers['activity'] = controller
            self.current_module = 'activity'
            
            # 如果是居民角色，设置权限限制
            if self.current_role == "resident":
                controller.set_resident_permissions()
            
            print(f"✅ 活动管理模块显示成功 - 用户角色: {self.current_role}")
            
        except Exception as e:
            print(f"❌ 活动管理模块显示失败: {e}")
            messagebox.showerror("系统错误", f"无法加载活动管理模块: {e}")
            # 显示失败时返回首页
            self._show_home_page()
    
    def show_statistics_management(self):
        """显示数据统计模块"""
        print("📊 正在显示数据统计模块...")
        if self.current_role == "admin":
            self._show_module('statistic', StatisticController, "数据统计")
        else:
            messagebox.showwarning("权限不足", "只有管理员可以访问数据统计功能")
    
    def _show_module(self, module_name, controller_class, title):
        """显示指定功能模块"""
        print(f"🔄 正在切换到{title}模块...")
        
        # 清除当前内容
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # 更新导航栏按钮状态（可选）
        self._update_nav_button_state(module_name)
        
        # 创建模块标题
        title_frame = ttk.Frame(self.content_frame)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        title_label = ttk.Label(title_frame, text=title, font=("Microsoft YaHei", 16, "bold"))
        title_label.pack(anchor=tk.W)
        
        
        # 创建分隔线
        separator = ttk.Separator(self.content_frame, orient='horizontal')
        separator.pack(fill=tk.X, pady=(0, 10))
        
        # 创建模块内容区域
        module_frame = ttk.Frame(self.content_frame)
        module_frame.pack(fill=tk.BOTH, expand=True)
        
        try:
            # 创建模块控制器 - 注意：这里传入parent和controller参数
            controller = controller_class(module_frame, self)
            self.controllers[module_name] = controller
            
            # 设置活动管理的权限控制
            if module_name == 'activity' and self.current_role == "resident":
                controller.set_resident_permissions()
            
            self.current_module = module_name
            print(f"✅ {title}模块显示成功")
            
        except TypeError as e:
            # 如果控制器不需要self参数，尝试不带参数创建
            try:
                controller = controller_class(module_frame)
                self.controllers[module_name] = controller
                self.current_module = module_name
                print(f"✅ {title}模块显示成功")
            except Exception as e2:
                print(f"❌ {title}模块显示失败: {e2}")
                messagebox.showerror("系统错误", f"无法加载{title}模块: {e2}")
                # 显示失败时返回首页
                self._show_home_page()
        except Exception as e:
            print(f"❌ {title}模块显示失败: {e}")
            messagebox.showerror("系统错误", f"无法加载{title}模块: {e}")
            # 显示失败时返回首页
            self._show_home_page()
    
    def _load_resident_info(self, username):
        """加载居民信息 - 直接访问属性版本"""
        try:
            from src.core.resident_management.db_crud import get_resident_by_id_card
            
            print(f"🔍 加载居民信息: {username}")
            
            # 获取Resident对象
            resident = get_resident_by_id_card(username)
            
            if resident:
                print(f"✅ 获取到Resident对象")
                
                # 直接访问已知属性（根据调试信息）
                self.current_resident_info = {
                    'name': resident.name,           # 居民姓名
                    'id_card': resident.id_card,     # 身份证号
                    'address': resident.address,     # 住址
                    'phone': '未填写',               # 电话字段可能需要从其他途径获取
                    'id': 0                          # ID可能需要从其他途径获取
                }
                
                print(f"🎉 成功加载居民 '{self.current_resident_info['name']}' 的信息")
                print(f"   住址: {self.current_resident_info['address']}")
                
                # 如果需要获取电话和ID，可能需要额外的查询
                # 这里添加额外查询的逻辑
                try:
                    import sqlite3
                    import os
                    
                    current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                    db_path = os.path.join(current_dir, 'data', 'smart_community.db')
                    
                    conn = sqlite3.connect(db_path)
                    cursor = conn.cursor()
                    
                    # 直接从resident表查询完整信息
                    cursor.execute("""
                        SELECT id, phone FROM resident WHERE id_card = ?
                    """, (username,))
                    
                    db_result = cursor.fetchone()
                    conn.close()
                    
                    if db_result:
                        self.current_resident_info['id'] = db_result[0]
                        self.current_resident_info['phone'] = db_result[1] if db_result[1] else '未填写'
                        print(f"   电话: {self.current_resident_info['phone']}")
                    else:
                        print(f"⚠️ 未从数据库获取到ID和电话")
                        
                except Exception as db_error:
                    print(f"⚠️ 查询数据库额外信息失败: {db_error}")
                
            else:
                print(f"⚠️ 未找到居民信息")
                # 检查username是否可能是user_auth表中的username字段
                try:
                    import sqlite3
                    import os
                    
                    current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                    db_path = os.path.join(current_dir, 'data', 'smart_community.db')
                    
                    conn = sqlite3.connect(db_path)
                    cursor = conn.cursor()
                    cursor.execute("SELECT id_card FROM user_auth WHERE username = ?", (username,))
                    auth_result = cursor.fetchone()
                    conn.close()
                    
                    if auth_result:
                        actual_id_card = auth_result[0]
                        print(f"ℹ️  {username} 是user_auth表中的username，对应身份证: {actual_id_card}")
                        # 使用实际身份证号重新查询
                        return self._load_resident_info(actual_id_card)
                    else:
                        # 创建默认信息
                        self.current_resident_info = {
                            'name': username,
                            'id_card': username,
                            'address': '未知地址',
                            'phone': '未填写',
                            'id': 0
                        }
                        
                except Exception as auth_error:
                    print(f"⚠️ 检查user_auth表失败: {auth_error}")
                    self.current_resident_info = {
                        'name': username,
                        'id_card': username,
                        'address': '未知地址',
                        'phone': '未填写',
                        'id': 0
                    }
                    
        except Exception as e:
            print(f"❌ 加载居民信息异常: {e}")
            import traceback
            traceback.print_exc()
            
            self.current_resident_info = {
                'name': username,
                'id_card': username,
                'address': '未知地址',
                'phone': '未填写',
                'id': 0
            }

    
    def _open_resident_profile(self):
        """打开居民个人中心"""
        print("👤 正在打开个人中心...")
        
        if not self.current_resident_info:
            messagebox.showerror("错误", "未找到居民信息")
            return
        
        try:
            from src.view.resident_profile_view import ResidentProfileView
            
            # 创建个人中心窗口，但不立即设置main_controller
            profile_window = ResidentProfileView(
                self.root, 
                self.current_resident_info
            )
            
            # 设置修改地址的回调
            profile_window.set_modify_callback(self._update_resident_address)
            
            # 延迟设置main_controller，避免触发其他模块
            profile_window.set_main_controller(self)
            
            print("✅ 个人中心打开成功")
            
        except Exception as e:
            print(f"❌ 打开个人中心失败: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("错误", f"打开个人中心失败: {str(e)}")
    
    def _update_resident_address(self, id_card, new_address):
        """更新居民住址"""
        try:
            from src.core.resident_management.db_crud import update_resident
            
            result = update_resident(id_card, {'address': new_address})
            if result:
                print(f"✅ 更新居民住址成功: {id_card} -> {new_address}")
                # 更新本地居民信息
                if self.current_resident_info:
                    self.current_resident_info['address'] = new_address
                return True
            else:
                print(f"❌ 更新居民住址失败: {id_card}")
                return False
        except Exception as e:
            print(f"❌ 更新居民住址异常: {e}")
            return False
    
    def _open_my_repairs(self, id_card):
        """打开我的报修记录"""
        print(f"🔧 打开居民 {id_card} 的报修记录...")
        
        # 先关闭个人中心窗口
        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Toplevel) and "居民个人中心" in widget.title():
                widget.destroy()
        
        # 清除当前内容，准备显示报修管理页面
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # 创建模块标题
        title_frame = ttk.Frame(self.content_frame)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 获取居民姓名用于标题
        resident_name = self.current_resident_info.get('name', '居民')
        title_label = ttk.Label(title_frame, 
                            text=f"🔧 我的报修 - {resident_name}", 
                            font=("Microsoft YaHei", 16, "bold"))
        title_label.pack(anchor=tk.W)
        
        # 创建分隔线
        separator = ttk.Separator(self.content_frame, orient='horizontal')
        separator.pack(fill=tk.X, pady=(0, 10))
        
        # 创建模块内容区域
        module_frame = ttk.Frame(self.content_frame)
        module_frame.pack(fill=tk.BOTH, expand=True)
        
        try:
            # 创建报修控制器，传入主控制器
            from src.controller.repair_controller import RepairController
            repair_controller = RepairController(module_frame, self)
            
            # 设置为居民模式
            repair_controller.set_resident_mode(self.current_resident_info)
            
            # 立即显示该居民的报修记录
            repair_controller.show_resident_repairs(id_card)
            
            # 保存控制器引用
            self.controllers['repair'] = repair_controller
            self.current_module = 'repair'
            
            print(f"✅ 我的报修界面显示成功 - {resident_name}")
            
        except Exception as e:
            print(f"❌ 打开我的报修失败: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("错误", f"打开我的报修失败: {str(e)}")
            # 失败时返回首页
            self._show_home_page()

    def _show_my_activities(self, resident_info):
        """显示我的活动视图"""
        print("🎯 正在显示我的活动...")
        
        # 清除当前内容
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # 更新导航栏按钮状态
        self._update_nav_button_state('my_activities')
        
        # 创建模块标题
        title_frame = ttk.Frame(self.content_frame)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        title_label = ttk.Label(title_frame, 
                            text=f"🎯 我的活动 - {resident_info.get('name', '居民')}", 
                            font=("Microsoft YaHei", 16, "bold"))
        title_label.pack(anchor=tk.W)
        
        # 创建分隔线
        separator = ttk.Separator(self.content_frame, orient='horizontal')
        separator.pack(fill=tk.X, pady=(0, 10))
        
        # 创建模块内容区域
        module_frame = ttk.Frame(self.content_frame)
        module_frame.pack(fill=tk.BOTH, expand=True)
        
        try:
            # 创建我的活动视图
            from src.view.activity_view import MyActivitiesView
            
            # 确保有activity_controller
            if 'activity' not in self.controllers:
                print("🔄 正在创建activity_controller...")
                from src.controller.activity_controller import ActivityController
                self.controllers['activity'] = ActivityController(module_frame, self)
            
            my_activities_view = MyActivitiesView(
                module_frame, 
                self.controllers['activity'], 
                resident_info,
                self  # 传入主控制器以便返回首页
            )
            
            my_activities_view.pack(fill=tk.BOTH, expand=True)
            
            self.current_module = 'my_activities'
            print("✅ 我的活动视图显示成功")
            
        except Exception as e:
            print(f"❌ 我的活动视图显示失败: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("错误", f"无法加载我的活动: {e}")
            # 失败时返回首页
            self._show_home_page()

    def _update_nav_button_state(self, active_module):
        """更新导航栏按钮状态（可选，用于高亮当前模块）"""
        if not self.nav_frame:
            return
        
        # 这里可以实现按钮的高亮状态
        # 例如，找到所有按钮并更新它们的样式
        for widget in self.nav_frame.winfo_children():
            if isinstance(widget, ttk.Button):
                # 移除现有样式
                widget.state(['!active', '!disabled'])
                
                # 设置当前活动按钮的样式
                if active_module == 'home' and widget['text'].startswith('🏠'):
                    widget.state(['active'])
                elif active_module == 'resident' and widget['text'].startswith('👥'):
                    widget.state(['active'])
                elif active_module == 'repair' and widget['text'].startswith('🔧'):
                    widget.state(['active'])
                elif active_module == 'announcement' and widget['text'].startswith('📢'):
                    widget.state(['active'])
                elif active_module == 'activity' and widget['text'].startswith('🎯'):
                    widget.state(['active'])
                elif active_module == 'statistic' and widget['text'].startswith('📊'):
                    widget.state(['active'])
    
    def _logout(self):
        """退出登录"""
        print("🚪 用户退出登录")
        
        # 停止首页的自动刷新
        if hasattr(self, 'home_controller') and self.home_controller:
            self.home_controller.pack_forget()
        
        self.current_user = None
        self.current_role = None
        self.current_resident_info = None
        
        # 清理界面
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # 重新显示登录界面
        self._show_login()
    
    def _apply_permissions(self):
        """应用权限控制"""
        print("🔒 正在应用权限控制...")
    
        # 根据角色控制各个模块的权限
        if self.current_role == "resident":
            # 普通居民权限限制
            self._apply_resident_permissions()
            print("🔒 应用普通居民权限限制")
        else:
            # 管理员全权限
            print("🔓 应用管理员全权限")

    def _apply_resident_permissions(self):
        """应用居民权限限制 - 修改为适应新的页面结构"""
        print("🔒 正在应用普通居民权限限制...")
        
        # 注意：导航栏按钮在创建时已经根据角色控制显示
        # 这里主要处理模块内部的权限控制
        
        # 设置各个功能控制器的居民权限（在模块显示时处理）
        print("✅ 居民权限限制将在模块加载时应用")
    
    def run(self):
        """运行应用程序"""
        print("🎬 启动应用程序主循环")
        self.root.mainloop()

    @staticmethod
    def update_database_structure():
        """更新数据库表结构"""
        try:
            from src.core.activity_management.activity_crud import update_activity_table_structure
            update_activity_table_structure()
            print("✅ 数据库表结构更新完成")
        except Exception as e:
            print(f"❌ 数据库表结构更新失败: {e}")
