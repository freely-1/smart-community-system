# src\view\home_page_view.py
import tkinter as tk
from tkinter import ttk
import sys
import os
import sqlite3

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class HomePageView(tk.Frame):
    """首页视图 - 使用正确的表名"""
    
    def __init__(self, parent, controller=None):
        super().__init__(parent)
        self.controller = controller
        self.refresh_interval = 5000  # 5秒自动刷新
        self.auto_refresh_id = None
        
        # 使用正确的表名
        self.table_names = {
            'resident': 'resident',
            'repair': 'repair', 
            'announcement': 'announcement',  
            'activity': 'activity'        
        }
        self.colors = {
            'primary': '#2c3e50',
            'secondary': '#3498db',
            'accent': '#e74c3c',
            'success': '#27ae60',
            'warning': '#f39c12',
            'light_bg': '#f8f9fa',
            'card_bg': '#ffffff',
            'text_primary': '#2c3e50',
            'text_secondary': '#6c757d',
            'border': '#dee2e6'
        }
        self.setup_ui()
        print("✅ 首页视图初始化成功")
    
    def setup_ui(self):
        """设置用户界面"""
        self.configure(bg='#f0f2f5')
        
        # 创建主容器，支持滚动
        self.main_container = tk.Frame(self, bg=self.colors['light_bg'])
        self.main_container.pack(fill='both', expand=True)
        
        # 创建可滚动画布
        self.canvas = tk.Canvas(self.main_container, bg=self.colors['light_bg'], highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.main_container, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=self.colors['light_bg'])
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas_frame = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        # 绑定画布配置事件
        self.canvas.bind('<Configure>', self._on_canvas_configure)
        
        # 鼠标滚轮绑定
        self._bind_mousewheel()
        
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        # 头部欢迎区域
        self.create_header(self.scrollable_frame)
        
        # 统计信息区域
        self.create_stats_section(self.scrollable_frame)
        
        # 功能导航区域
        self.create_navigation_section(self.scrollable_frame)
        
        # 底部信息区域
        self.create_footer(self.scrollable_frame)
        
        # 加载统计数据
        self.load_statistics()
    
    def _on_canvas_configure(self, event):
        """调整滚动框架的宽度以适应画布"""
        canvas_width = event.width
        self.canvas.itemconfig(self.canvas_frame, width=canvas_width)

    def _bind_mousewheel(self):
        """绑定鼠标滚轮事件 - 修复版本"""
        # 绑定到画布
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind("<Button-4>", self._on_mousewheel)  # Linux 上滚
        self.canvas.bind("<Button-5>", self._on_mousewheel)  # Linux 下滚
        
        # 绑定到可滚动框架及其所有子部件
        self._bind_mousewheel_to_children(self.scrollable_frame)
        
        # 当有新的子部件添加到可滚动框架时，也绑定滚轮事件
        self.scrollable_frame.bind('<Map>', lambda e: self._bind_mousewheel_to_children(self.scrollable_frame))
    
    def _bind_mousewheel_to_children(self, widget):
        """递归绑定鼠标滚轮到所有子部件"""
        children = widget.winfo_children()
        for child in children:
            # 绑定滚轮事件
            child.bind("<MouseWheel>", self._on_mousewheel)
            child.bind("<Button-4>", self._on_mousewheel)
            child.bind("<Button-5>", self._on_mousewheel)
            
            # 递归绑定子部件的子部件
            self._bind_mousewheel_to_children(child)
    
    def _on_mousewheel(self, event):
        """处理鼠标滚轮滚动 - 修复版本"""
        # Windows 和 Mac
        if event.delta:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        # Linux
        elif event.num == 4:
            self.canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            self.canvas.yview_scroll(1, "units")
    
    def create_header(self, parent):
        """创建头部欢迎区域"""
        header_frame = tk.Frame(parent, bg=self.colors['primary'])
        header_frame.pack(fill='x', pady=(0, 10), padx=15)
        
        content_frame = tk.Frame(header_frame, bg=self.colors['primary'])
        content_frame.pack(expand=True, fill='both', padx=15, pady=15)
        
        text_frame = tk.Frame(content_frame, bg=self.colors['primary'])
        text_frame.pack(side=tk.LEFT, fill='both', expand=True)
        
        title_label = tk.Label(text_frame, 
                              text="智慧社区信息管理系统",
                              font=('Microsoft YaHei', 18, 'bold'),
                              bg=self.colors['primary'],
                              fg='white',
                              justify=tk.LEFT)
        title_label.pack(anchor='w', pady=(0, 6))
        
        # 显示当前用户信息
        user_info = self.get_current_user_info()
        welcome_label = tk.Label(text_frame,
                               text=f"欢迎使用智慧社区综合管理平台 - {user_info}",
                               font=('Microsoft YaHei', 10),
                               bg=self.colors['primary'],
                               fg='#e6f7ff',
                               justify=tk.LEFT)
        welcome_label.pack(anchor='w', pady=(0, 4))
        
        features_label = tk.Label(text_frame,
                                text="居民信息管理 • 报修处理 • 公告发布 • 活动管理 • 数据统计",
                                font=('Microsoft YaHei', 8),
                                bg=self.colors['primary'],
                                fg='#bae7ff',
                                justify=tk.LEFT)
        features_label.pack(anchor='w')
        
        icon_frame = tk.Frame(content_frame, bg=self.colors['primary'])
        icon_frame.pack(side=tk.RIGHT, fill='y')
        
        icon_label = tk.Label(icon_frame,
                            text="🏠",
                            font=('Arial', 28),
                            bg=self.colors['primary'],
                            fg='white')
        icon_label.pack(pady=5)
    
    def get_current_user_info(self):
        """获取当前用户信息"""
        if self.controller and hasattr(self.controller, 'current_user'):
            user = self.controller.current_user
            return f"{user.username} ({user.role.desc})"
        return "未登录用户"
    
    def create_stats_section(self, parent):
        """创建统计信息区域"""
        stats_container = tk.Frame(parent, bg='#f0f2f5', padx=15, pady=8)
        stats_container.pack(fill='x', pady=(0, 15))
        
        stats_title = tk.Label(stats_container,
                              text="📊 系统概览",
                              font=('Microsoft YaHei', 14, 'bold'),
                              bg='#f0f2f5',
                              fg='#262626')
        stats_title.pack(anchor='w', pady=(0, 15))
        
        cards_frame = tk.Frame(stats_container, bg='#f0f2f5')
        cards_frame.pack(fill='x')
        
        # 根据您的项目结构调整统计卡片
        stats_cards = [
            {
                'title': '居民总数',
                'icon': '👥',
                'key': 'resident_count',
                'color': self.colors['secondary'],
                'suffix': '人'
            },
            {
                'title': '待处理报修',
                'icon': '🔧', 
                'key': 'pending_repairs',
                'color': self.colors['accent'],
                'suffix': '条'
            },
            {
                'title': '公告数量',
                'icon': '📢',
                'key': 'announcement_count',
                'color': self.colors['success'],
                'suffix': '条'
            },
            {
                'title': '活动数量',
                'icon': '🎯',
                'key': 'activity_count',
                'color': self.colors['warning'],
                'suffix': '个'
            }
        ]
        
        self.stats_labels = {}
        
        for i, card in enumerate(stats_cards):
            card_frame = tk.Frame(cards_frame, bg='white', relief='raised', bd=1, width=275, height=80)
            card_frame.grid(row=0, column=i, padx=6, pady=4, sticky='nsew')
            card_frame.pack_propagate(False)
            
            cards_frame.columnconfigure(i, weight=1)
            
            content_frame = tk.Frame(card_frame, bg='white', padx=10, pady=8)
            content_frame.pack(fill='both', expand=True)
            
            icon_title_frame = tk.Frame(content_frame, bg='white')
            icon_title_frame.pack(fill='x', pady=(0, 5))
            
            icon_label = tk.Label(icon_title_frame,
                                text=card['icon'],
                                font=('Arial', 12),
                                bg='white')
            icon_label.pack(side=tk.LEFT)
            
            title_label = tk.Label(icon_title_frame,
                                 text=card['title'],
                                 font=('Microsoft YaHei', 8),
                                 bg='white',
                                 fg='#595959')
            title_label.pack(side=tk.LEFT, padx=(4, 0))
            
            value_label = tk.Label(content_frame,
                                 text="0",
                                 font=('Microsoft YaHei', 16, 'bold'),
                                 bg='white',
                                 fg=card['color'])
            value_label.pack(anchor='w')
            
            suffix_label = tk.Label(content_frame,
                                  text=card['suffix'],
                                  font=('Microsoft YaHei', 7),
                                  bg='white',
                                  fg='#8c8c8c')
            suffix_label.pack(anchor='w')
            
            self.stats_labels[card['key']] = value_label
    
    def create_navigation_section(self, parent):
        """创建功能导航区域"""
        nav_container = tk.Frame(parent, bg='#f0f2f5', padx=15, pady=15)
        nav_container.pack(fill='both', expand=True)
        
        nav_title = tk.Label(nav_container,
                            text="🚀 功能导航",
                            font=('Microsoft YaHei', 14, 'bold'),
                            bg='#f0f2f5',
                            fg='#262626')
        nav_title.pack(anchor='w', pady=(0, 15))
        
        buttons_container = tk.Frame(nav_container, bg='#f0f2f5')
        buttons_container.pack(fill='both', expand=True)
        
        # 根据用户角色显示不同的导航按钮
        if self.controller and self.controller.current_role != "resident":
            # 管理员功能
            nav_buttons = [
                {
                    'title': '居民信息管理',
                    'description': '管理社区居民基本信息',
                    'icon': '👥',
                    'color': '#1890ff',
                    'command': self.controller.show_resident_management 
                },
                {
                    'title': '报修管理', 
                    'description': '处理居民报修请求',
                    'icon': '🔧',
                    'color': '#fa541c',
                    'command': self.controller.show_repair_management
                },
                {
                    'title': '公告管理',
                    'description': '发布和管理社区公告',
                    'icon': '📢',
                    'color': '#52c41a',
                    'command': self.controller.show_announcement_management
                },
                {
                    'title': '活动管理',
                    'description': '组织和管理社区活动',
                    'icon': '🎯',
                    'color': '#722ed1',
                    'command': self.controller.show_activity_management
                },
                {
                    'title': '数据统计',
                    'description': '查看系统数据统计和图表',
                    'icon': '📊',
                    'color': '#9b59b6',
                    'command': self.controller.show_statistics_management
                }
            ]
        else:
            # 普通居民功能
            nav_buttons = [
                {
                    'title': '个人中心',
                    'description': '查看和修改个人信息',
                    'icon': '👤',
                    'color': '#1890ff',
                    'command': self.controller._open_resident_profile
                },
                {
                    'title': '我要报修', 
                    'description': '提交物业报修申请',
                    'icon': '🔧',
                    'color': '#fa541c',
                    'command': self.controller.show_repair_management
                },
                {
                    'title': '查看公告',
                    'description': '查看社区最新通知公告',
                    'icon': '📢',
                    'color': '#52c41a',
                    'command': self.controller.show_announcement_management
                },
                {
                    'title': '活动报名',
                    'description': '报名参加社区活动',
                    'icon': '🎯',
                    'color': '#722ed1',
                    'command': self.controller.show_activity_management
                }
            ]
        
        # 移除原来按行布局的方式，改为垂直布局
        for config in nav_buttons:
            self.create_nav_button(buttons_container, config)
    
    def _open_resident_profile(self):
        """打开居民个人资料页面"""
        try:
            if self.controller and hasattr(self.controller, 'show_resident_profile'):
                self.controller.show_resident_profile()
            elif self.controller and hasattr(self.controller, '_open_resident_profile'):
                self.controller._open_resident_profile()
            else:
                print("⚠️ 个人中心功能暂不可用")
        except Exception as e:
            print(f"❌ 打开个人中心失败: {e}")
    
    def create_nav_button(self, parent, config):
        """创建单个导航按钮"""
        button_frame = tk.Frame(parent, bg='#f0f2f5')
        button_frame.pack(fill='x', pady=6, padx=8)
        
        btn = tk.Button(button_frame,
                       text=f"{config['icon']} {config['title']}",
                       bg='white',
                       fg=config['color'],
                       font=('Microsoft YaHei', 11, 'bold'),
                       relief='raised',
                       bd=2,
                       cursor='hand2',
                       command=config['command'],
                       height=2,
                       anchor='w',
                       padx=15)
        btn.pack(fill='x', padx=4, pady=2)
        
        desc_label = tk.Label(button_frame,
                            text=config['description'],
                            font=('Microsoft YaHei', 8),
                            bg='#f0f2f5',
                            fg='#595959',
                            justify=tk.LEFT)
        desc_label.pack(anchor='w', padx=12, pady=(2, 0))
        
        def on_enter(e):
            btn.config(bg=config['color'], fg='white')
        
        def on_leave(e):
            btn.config(bg='white', fg=config['color'])
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
    
    def create_footer(self, parent):
        """创建底部信息区域"""
        footer_frame = tk.Frame(parent, bg='#f0f2f5', padx=15, pady=12)
        footer_frame.pack(fill='x', side=tk.BOTTOM)
        
        separator = tk.Frame(footer_frame, bg='#d9d9d9', height=1)
        separator.pack(fill='x', pady=(0, 8))
        
        tips_text = "💡 使用提示：点击功能按钮进入相应模块 • 数据每5秒自动刷新 • 支持鼠标滚轮滚动"
        
        tips_label = tk.Label(footer_frame,
                            text=tips_text,
                            font=('Microsoft YaHei', 8),
                            bg='#f0f2f5',
                            fg='#595959',
                            justify=tk.LEFT)
        tips_label.pack(anchor='w')
        
        version_label = tk.Label(footer_frame,
                               text="智慧社区管理系统 v2.0.0",
                               font=('Microsoft YaHei', 7),
                               bg='#f0f2f5',
                               fg='#8c8c8c')
        version_label.pack(anchor='e', side=tk.BOTTOM)
    
    def load_statistics(self):
        """加载统计数据"""
        try:
            print("=" * 50)
            print("🔄 开始加载首页统计数据...")
            
            # 获取各项统计数据
            resident_count = self.get_resident_count()
            pending_repairs = self.get_pending_repairs()
            announcement_count = self.get_announcement_count()
            activity_count = self.get_activity_count()
            
            print(f"👥 居民总数: {resident_count}")
            print(f"🔧 待处理报修: {pending_repairs}")
            print(f"📢 公告总数: {announcement_count}")
            print(f"🎯 活动数量: {activity_count}")
            
            # 更新界面显示
            if 'resident_count' in self.stats_labels:
                self.stats_labels['resident_count'].config(text=f'{resident_count}')
            if 'pending_repairs' in self.stats_labels:
                self.stats_labels['pending_repairs'].config(text=f'{pending_repairs}')
            if 'announcement_count' in self.stats_labels:
                self.stats_labels['announcement_count'].config(text=f'{announcement_count}')
            if 'activity_count' in self.stats_labels:
                self.stats_labels['activity_count'].config(text=f'{activity_count}')
            
            print(f"✅ 首页统计数据加载完成")
            print("=" * 50)
            
        except Exception as e:
            print(f"❌ 加载统计数据失败: {e}")
            import traceback
            traceback.print_exc()
    
    def get_resident_count(self):
        """获取居民数量"""
        try:
            # 方式1: 通过控制器获取居民列表，然后计算数量
            if self.controller and hasattr(self.controller, 'resident_controller'):
                residents = self.controller.resident_controller.get_all_residents()
                return len(residents) if residents else 0
            
            # 方式2: 直接数据库查询
            return self._get_count_direct(self.table_names['resident'])
                
        except Exception as e:
            print(f"❌ 获取居民数量失败: {e}")
            return 0
    
    def get_pending_repairs(self):
        """获取待处理报修数量"""
        try:
            return self._get_count_direct(self.table_names['repair'], "status = '待受理'")
            
        except Exception as e:
            print(f"❌ 获取待处理报修数量失败: {e}")
            return 0
    
    def get_announcement_count(self):
        """获取公告数量"""
        try:
            return self._get_count_direct(self.table_names['announcement'])
                
        except Exception as e:
            print(f"❌ 获取公告数量失败: {e}")
            return 0
    
    def get_activity_count(self):
        """获取活动数量"""
        try:
            return self._get_count_direct(self.table_names['activity'])
                
        except Exception as e:
            print(f"❌ 获取活动数量失败: {e}")
            return 0
    
    def _get_count_direct(self, table_name, condition=None):
        """直接数据库查询"""
        try:
            if not table_name:
                return 0
                
            current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            db_path = os.path.join(current_dir, 'data', 'smart_community.db')
            
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            if condition:
                query = f"SELECT COUNT(*) FROM {table_name} WHERE {condition}"
            else:
                query = f"SELECT COUNT(*) FROM {table_name}"
            
            cursor.execute(query)
            count = cursor.fetchone()[0]
            conn.close()
            return count
            
        except Exception as e:
            print(f"❌ 查询{table_name}数量失败: {e}")
            return 0
    
    def start_auto_refresh(self):
        """启动自动刷新"""
        if self.auto_refresh_id:
            self.after_cancel(self.auto_refresh_id)
        
        self.auto_refresh_id = self.after(self.refresh_interval, self.auto_refresh)
        print(f"🔄 首页自动刷新已启动，间隔: {self.refresh_interval}ms")
    
    def auto_refresh(self):
        """自动刷新数据"""
        self.load_statistics()
        self.auto_refresh_id = self.after(self.refresh_interval, self.auto_refresh)
    
    def pack(self, **kwargs):
        """显示首页并启动自动刷新"""
        kwargs['fill'] = 'both'
        kwargs['expand'] = True
        super().pack(**kwargs)
        print("✅ 首页显示")
        self.load_statistics()
        self.start_auto_refresh()
    
    def pack_forget(self):
        """隐藏首页并停止自动刷新"""
        if self.auto_refresh_id:
            self.after_cancel(self.auto_refresh_id)
            self.auto_refresh_id = None
            print("🛑 首页自动刷新已停止")
        
        super().pack_forget()
        print("✅ 首页隐藏")
    
    def refresh_data(self):
        """供外部调用的刷新接口"""
        self.load_statistics()