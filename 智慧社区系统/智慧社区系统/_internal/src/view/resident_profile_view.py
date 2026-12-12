import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable, Optional
import sys
import os
import time

class ResidentProfileView(tk.Toplevel):
    """居民个人中心"""
    
    def __init__(self, parent, resident_info: dict, main_controller=None):
        super().__init__(parent)
        self.title("居民个人中心")
        self.geometry("550x480")
        self.configure(bg='#f0f2f5')
        self.resizable(False, False)
        
        # 模态窗口设置
        self.transient(parent)  # 设置为主窗口的子窗口
        self.grab_set()         # 锁定焦点到此窗口
        self.focus_force()      # 强制获取焦点
        
        # 绑定关闭事件，确保正确释放grab
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        
        self.resident_info = resident_info
        self.modify_callback: Optional[Callable] = None
        self.main_controller = main_controller  # 主控制器引用
        self.activity_controller = None  # 活动控制器引用
        
        print(f"🔍 ResidentProfileView初始化，居民: {resident_info.get('name', '未知')}")
        
        # 标题区域
        self._create_title_frame()
        
        # 内容区域
        self._create_content_widgets()
        
        self._center_window()
        
        
    def _on_close(self):
        """窗口关闭时的清理"""
        try:
            self.grab_release()  # 释放锁定
        except:
            pass
        self.destroy()
    
    def _create_title_frame(self):
        """创建标题区域"""
        title_frame = tk.Frame(self, bg='#2c3e50')
        title_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(title_frame, text="👤 居民个人中心", 
                font=('Microsoft YaHei', 16, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=12)
    
    def _create_content_widgets(self):
        """创建内容组件"""
        # 主容器
        main_frame = tk.Frame(self, bg='#f0f2f5', padx=20, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 个人信息面板
        self._create_info_panel(main_frame)
        
        # 功能菜单面板
        self._create_function_panel(main_frame)
        
        # 配置权重
        main_frame.columnconfigure(0, weight=1)
    
    def _create_info_panel(self, parent):
        """创建个人信息面板"""
        info_frame = tk.Frame(parent, bg='white', relief='raised', bd=1)
        info_frame.pack(fill=tk.X, pady=(0, 15))
        
        # 标题
        title_label = tk.Label(info_frame, text="个人信息", 
                              font=('Microsoft YaHei', 12, 'bold'),
                              bg='white', fg='#262626')
        title_label.pack(anchor='w', padx=15, pady=(12, 10))
        
        # 创建表单内容
        form_frame = tk.Frame(info_frame, bg='white')
        form_frame.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        # 姓名
        self._create_form_field(form_frame, "姓名:", 0, 
                               self.resident_info.get('name', ''), False)
        
        # 身份证号
        self._create_form_field(form_frame, "身份证号:", 1, 
                               self.resident_info.get('id_card', ''), False)
        
        # 住址（可编辑）
        self._create_form_field(form_frame, "住址:", 2, 
                               self.resident_info.get('address', ''), True)
    
    def _create_form_field(self, parent, label_text, row, value, editable):
        """创建表单字段"""
        label = tk.Label(parent, text=label_text,
                        bg='white', fg='#262626',
                        font=('Microsoft YaHei', 10))
        label.grid(row=row, column=0, sticky=tk.W, padx=(0, 15), pady=8)
        
        var_name = label_text.replace(":", "").strip()
        var_name = 'address_var' if var_name == '住址' else f'{var_name.lower()}_var'
        
        var = tk.StringVar(value=value)
        setattr(self, var_name, var)
        
        entry = tk.Entry(parent, textvariable=var, width=35,
                        font=('Microsoft YaHei', 9),
                        relief='solid', bd=1)
        entry.grid(row=row, column=1, sticky=tk.W+tk.E, pady=8)
        
        if not editable:
            entry.config(state='readonly', bg='#f5f5f5')
        
        # 如果是住址字段，保存引用
        if var_name == 'address_var':
            self.address_entry = entry
        
        # 配置列权重
        parent.columnconfigure(0, weight=0)
        parent.columnconfigure(1, weight=1)
    
    def _create_function_panel(self, parent):
        """创建功能菜单面板"""
        func_frame = tk.Frame(parent, bg='white', relief='raised', bd=1)
        func_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 标题
        title_label = tk.Label(func_frame, text="功能菜单", 
                              font=('Microsoft YaHei', 12, 'bold'),
                              bg='white', fg='#262626')
        title_label.pack(anchor='w', padx=15, pady=(12, 15))
        
        # 按钮容器
        btn_frame = tk.Frame(func_frame, bg='white')
        btn_frame.pack(fill=tk.X, padx=15, pady=(0, 20))
        
        button_style = {
            'bg': 'white',
            'fg': '#1890ff',
            'font': ('Microsoft YaHei', 10, 'bold'),
            'relief': 'raised',
            'bd': 2,
            'cursor': 'hand2',
            'height': 1,
            'width': 15,
            'padx': 12,
            'pady': 6
        }
        
        hover_style = {'bg': '#1890ff', 'fg': 'white'}
        
        # 修改住址按钮
        self.modify_btn = tk.Button(btn_frame, text="🏠 修改住址", 
                                   **button_style,
                                   command=self._modify_address)
        self.modify_btn.grid(row=0, column=0, padx=(0, 15))
        self._bind_hover_effect(self.modify_btn, hover_style, button_style)
        
        # 我的报修按钮
        self.view_repairs_btn = tk.Button(btn_frame, text="🔧 我的报修", 
                                         **button_style,
                                         command=self._view_my_repairs)
        self.view_repairs_btn.grid(row=0, column=1, padx=(0, 15))
        self._bind_hover_effect(self.view_repairs_btn, hover_style, button_style)
        
        # 我的活动按钮 - 总是可用
        self.view_activities_btn = tk.Button(btn_frame, text="🎯 我的活动", 
                                           **button_style,
                                           command=self._view_my_activities)
        self.view_activities_btn.grid(row=0, column=2, padx=(0, 0))
        self._bind_hover_effect(self.view_activities_btn, hover_style, button_style)
        
        # 配置列权重
        for i in range(3):
            btn_frame.columnconfigure(i, weight=1)
    
    def _bind_hover_effect(self, widget, hover_style, normal_style):
        """绑定鼠标悬停效果"""
        def on_enter(e):
            if widget['state'] == 'normal':
                widget.config(**hover_style)
        
        def on_leave(e):
            if widget['state'] == 'normal':
                widget.config(**normal_style)
        
        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)
    
    def _try_import_activity_view(self):
        """尝试导入activity_view模块"""
        self.ACTIVITY_VIEW_AVAILABLE = False
        self.MyActivitiesWindow = None
        
        try:
            # 方法1：尝试从当前目录导入
            current_dir = os.path.dirname(os.path.abspath(__file__))
            
            # 检查activity_view.py是否存在
            activity_view_path = os.path.join(current_dir, "activity_view.py")
            if not os.path.exists(activity_view_path):
                # 尝试查找其他路径
                activity_view_path = os.path.join(current_dir, "..", "view", "activity_view.py")
                activity_view_path = os.path.normpath(activity_view_path)
            
            if os.path.exists(activity_view_path):
                # 动态导入模块
                import importlib.util
                spec = importlib.util.spec_from_file_location("activity_view", activity_view_path)
                activity_module = importlib.util.module_from_spec(spec)
                sys.modules["activity_view"] = activity_module
                spec.loader.exec_module(activity_module)
                
                # 获取MyActivitiesWindow类
                if hasattr(activity_module, 'MyActivitiesWindow'):
                    self.MyActivitiesWindow = activity_module.MyActivitiesWindow
                    self.ACTIVITY_VIEW_AVAILABLE = True
                    print("✅ 成功导入MyActivitiesWindow")
                else:
                    print("⚠️ activity_view模块中没有MyActivitiesWindow类")
            else:
                print(f"⚠️ 未找到activity_view.py文件: {activity_view_path}")
                
        except Exception as e:
            print(f"⚠️ 导入activity_view失败: {e}")
    
    def _center_window(self):
        """窗口居中显示"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'+{x}+{y}')
    
    def set_modify_callback(self, callback: Callable):
        """设置修改回调"""
        self.modify_callback = callback
    
    def set_main_controller(self, main_controller):
        """设置主控制器引用"""
        self.main_controller = main_controller
        
        # 当设置main_controller时，尝试获取activity_controller
        if main_controller and hasattr(main_controller, 'controllers') and 'activity' in main_controller.controllers:
            self.activity_controller = main_controller.controllers['activity']
            print(f"✅ 获取到activity_controller引用")
    
    def set_activity_controller(self, activity_controller):
        """设置活动控制器引用"""
        self.activity_controller = activity_controller
    
    def _modify_address(self):
        """修改住址"""
        new_address = self.address_var.get().strip()
        if not new_address:
            messagebox.showwarning("输入错误", "住址不能为空")
            return
        
        if self.modify_callback:
            self.modify_callback(self.resident_info['id_card'], new_address)
            messagebox.showinfo("修改成功", "住址修改成功")
    '''
    def _view_my_repairs(self):
        """查看我的报修"""
        if self.main_controller and hasattr(self.main_controller, '_open_my_repairs'):
            self.main_controller._open_my_repairs(self.resident_info['id_card'])
        else:
            messagebox.showinfo("功能提示", "跳转到我的报修记录页面")
    '''

    def _view_my_repairs(self):
        """查看我的报修"""
        if self.main_controller and hasattr(self.main_controller, '_open_my_repairs'):
            # 传递居民身份证号
            self.main_controller._open_my_repairs(self.resident_info['id_card'])
        else:
            # 备用方案：显示提示
            from tkinter import messagebox
            messagebox.showinfo("功能提示", f"将显示居民 {self.resident_info['name']} 的报修记录")
            
            # 或者尝试直接创建独立窗口
            self._view_my_repairs_direct()

    def _view_my_repairs_direct(self):
        """直接创建我的报修窗口"""
        try:
            # 尝试导入MyRepairsWindow
            if not hasattr(self, 'MyRepairsWindow') or not self.MyRepairsWindow:
                self._try_import_repair_view()
            
            if not hasattr(self, 'MyRepairsWindow') or not self.MyRepairsWindow:
                messagebox.showerror("功能不可用", "无法加载我的报修模块")
                return
            
            # 检查是否已经有repair_controller
            repair_controller = None
            
            # 方法1：从main_controller获取
            if self.main_controller and hasattr(self.main_controller, 'controllers'):
                if 'repair' in self.main_controller.controllers:
                    repair_controller = self.main_controller.controllers['repair']
                    print("✅ 从main_controller获取到repair_controller")
            
            # 方法2：如果没有，尝试直接创建RepairController
            if not repair_controller:
                try:
                    from src.controller.repair_controller import RepairController
                    # 创建一个新的修复控制器
                    repair_controller = RepairController(self)
                    print("✅ 直接创建了RepairController")
                except ImportError:
                    # 创建模拟控制器
                    class MockRepairController:
                        def __init__(self):
                            print("📝 创建了MockRepairController")
                        
                        def get_user_repairs(self, id_card):
                            """获取用户报修记录"""
                            return [
                                {
                                    "repair_no": "R202312150001",
                                    "content": "卫生间水管漏水",
                                    "status": "处理中",
                                    "create_time": "2023-12-15 10:30",
                                    "handler": "张三"
                                },
                                {
                                    "repair_no": "R202312120001",
                                    "content": "厨房灯不亮",
                                    "status": "已完成",
                                    "create_time": "2023-12-12 14:20",
                                    "handler": "李四"
                                }
                            ]
                    
                    repair_controller = MockRepairController()
            
            # 创建我的报修窗口
            my_repairs_window = self.MyRepairsWindow(self, repair_controller, self.resident_info)
            print("✅ 我的报修窗口创建成功")
            
        except Exception as e:
            print(f"❌ 创建我的报修窗口失败: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("错误", f"创建我的报修窗口失败: {str(e)}")
    
    def _try_import_repair_view(self):
        """尝试导入repair_view模块"""
        self.REPAIR_VIEW_AVAILABLE = False
        self.MyRepairsWindow = None
        
        try:
            import sys
            import os
            import importlib.util
            
            # 尝试从多个路径查找 my_repairs_view.py
            current_dir = os.path.dirname(os.path.abspath(__file__))
            possible_paths = [
                os.path.join(current_dir, "my_repairs_view.py"),  # 同一目录
                os.path.join(current_dir, "repair_view.py"),       # 可能在其他文件
                os.path.join(current_dir, "..", "view", "my_repairs_view.py"),
                os.path.join(current_dir, "..", "view", "repair_view.py"),
                os.path.join(current_dir, "src", "view", "my_repairs_view.py"),
                os.path.join(current_dir, "src", "view", "repair_view.py"),
            ]
            
            target_path = None
            for path in possible_paths:
                path = os.path.normpath(path)
                if os.path.exists(path):
                    target_path = path
                    print(f"✅ 找到视图文件: {path}")
                    break
            
            if not target_path:
                print("⚠️ 未找到my_repairs_view.py或repair_view.py文件")
                return
            
            # 动态导入模块
            module_name = "my_repairs_view" if "my_repairs_view" in target_path else "repair_view"
            spec = importlib.util.spec_from_file_location(module_name, target_path)
            repair_module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = repair_module
            spec.loader.exec_module(repair_module)
            
            # 获取MyRepairsWindow类
            if hasattr(repair_module, 'MyRepairsWindow'):
                self.MyRepairsWindow = repair_module.MyRepairsWindow
                self.REPAIR_VIEW_AVAILABLE = True
                print("✅ 成功导入MyRepairsWindow")
            elif hasattr(repair_module, 'RepairMainView'):
                # 如果没有MyRepairsWindow，检查是否有RepairMainView
                print("⚠️ 没有找到MyRepairsWindow类，但有RepairMainView")
            else:
                print("⚠️ 模块中没有MyRepairsWindow类")
                
        except Exception as e:
            print(f"⚠️ 导入repair_view失败: {e}")

    def _view_my_activities(self):
        """查看我的活动 - 在主窗口中显示"""
        try:
            print("🎯 点击了我的活动按钮")
            print(f"🎯 居民信息: {self.resident_info}")
            
            # 1. 首先确保main_controller存在
            if not self.main_controller:
                print("❌ [DEBUG] 错误：没有main_controller引用")
                messagebox.showerror("系统错误", "无法连接到主控制器")
                return
            
            # 2. 检查是否有activity_controller
            if 'activity' not in self.main_controller.controllers:
                print("🔄 [DEBUG] activity_controller不存在，正在创建...")
                try:
                    # 尝试导入ActivityController
                    from src.controller.activity_controller import ActivityController
                    
                    # 创建activity_controller
                    self.main_controller.controllers['activity'] = ActivityController(
                        self.main_controller.content_frame, 
                        self.main_controller
                    )
                except ImportError as import_err:
                    print(f"❌ [DEBUG] 导入ActivityController失败: {import_err}")
                    messagebox.showerror("模块错误", f"无法加载活动模块: {import_err}")
                    return
                except Exception as controller_err:
                    print(f"❌ [DEBUG] 创建activity_controller失败: {controller_err}")
                    import traceback
                    traceback.print_exc()
                    messagebox.showerror("控制器错误", f"创建活动控制器失败: {controller_err}")
                    return
            
            # 3. 验证MyActivitiesView是否可以导入
            try:
                # 尝试导入MyActivitiesView
                from src.view.activity_view import MyActivitiesView
                print("✅ 成功导入MyActivitiesView")
            except ImportError as view_err:
                print(f"❌ [DEBUG] 导入MyActivitiesView失败: {view_err}")
                messagebox.showerror("视图错误", f"无法加载我的活动视图: {view_err}")
                
                # 提供备用方案
                if messagebox.askyesno("备用方案", "无法找到我的活动视图，是否跳转到活动管理页面？"):
                    self._view_activities_alternative()
                return
            
            # 4. 关闭个人中心窗口
            print("🔄 正在关闭个人中心窗口...")
            self.destroy()
            
            # 5. 在主窗口中显示我的活动
            if hasattr(self.main_controller, '_show_my_activities'):
                self.main_controller._show_my_activities(self.resident_info)
                print("✅ 成功调用_show_my_activities方法")
            else:
                print("❌ [DEBUG] main_controller没有_show_my_activities方法")
                
                # 尝试备用方法
                self._show_my_activities_direct()
            
        except Exception as e:
            print(f"❌ [DEBUG] 打开我的活动失败: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("错误", f"打开我的活动失败: {str(e)}")

    def _view_activities_alternative(self):
        """查看我的活动备用方案"""
        try:
            print("🔄 [DEBUG] 使用备用方案打开我的活动")
            
            # 关闭个人中心
            self.destroy()
            
            # 显示活动管理页面
            if self.main_controller:
                self.main_controller.show_activity_management()
                
                # 尝试在活动管理页面显示我的活动
                if 'activity' in self.main_controller.controllers:
                    activity_controller = self.main_controller.controllers['activity']
                    
                    # 尝试调用特定方法显示该居民的活动
                    if hasattr(activity_controller, 'show_resident_activities'):
                        activity_controller.show_resident_activities(self.resident_info.get('id_card', ''))
                    elif hasattr(activity_controller, 'filter_by_resident'):
                        activity_controller.filter_by_resident(self.resident_info.get('id_card', ''))
                    
        except Exception as e:
            print(f"❌ [DEBUG] 备用方案失败: {e}")
    
    def _show_my_activities_direct(self):
        """直接显示我的活动视图"""
        try:
            
            # 关闭个人中心窗口
            self.destroy()
            
            # 创建独立的我的活动窗口（备选方案）
            if hasattr(self.main_controller, 'content_frame'):
                # 在主窗口的内容区域创建
                from src.view.activity_view import MyActivitiesView
                
                # 清除当前内容
                for widget in self.main_controller.content_frame.winfo_children():
                    widget.destroy()
                
                # 创建标题
                title_frame = ttk.Frame(self.main_controller.content_frame)
                title_frame.pack(fill=tk.X, pady=(0, 10))
                
                title_label = ttk.Label(title_frame, 
                                      text=f"🎯 我的活动 - {self.resident_info.get('name', '居民')}", 
                                      font=("Microsoft YaHei", 16, "bold"))
                title_label.pack(anchor=tk.W)
                
                # 创建分隔线
                separator = ttk.Separator(self.main_controller.content_frame, orient='horizontal')
                separator.pack(fill=tk.X, pady=(0, 10))
                
                # 创建内容区域
                module_frame = ttk.Frame(self.main_controller.content_frame)
                module_frame.pack(fill=tk.BOTH, expand=True)
                
                # 创建我的活动视图
                my_activities_view = MyActivitiesView(
                    module_frame, 
                    self.main_controller.controllers['activity'], 
                    self.resident_info,
                    self.main_controller
                )
                
                my_activities_view.pack(fill=tk.BOTH, expand=True)
                
                print("✅ 直接显示我的活动视图成功")
            else:
                print("❌ [DEBUG] 无法直接显示，缺少content_frame")
                
        except Exception as e:
            print(f"❌ [DEBUG] 直接显示失败: {e}")
            import traceback
            traceback.print_exc()