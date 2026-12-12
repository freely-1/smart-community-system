# src/view/resident_view.py
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from typing import List, Callable, Optional
import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, project_root)

from src.core.resident_management.resident_model import Resident

class ResidentMainView(tk.Frame):
    """居民信息管理主界面 (适配标签页模式)"""
    
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.configure(bg='#f0f2f5')
        self.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        self.controller = None
        
        # 窗口引用管理
        self.add_form = None
        self.search_form = None
        self.import_form = None
        
        # 分页参数
        self.page_size = 10  # 每页显示10条
        self.current_page = 1  # 当前页码
        self.total_pages = 1  # 总页数
        
        # 创建界面组件
        self._create_toolbar()
        self._create_table()
        self._create_pagination()
        self._create_status_bar()
    
    def _create_toolbar(self):
        """创建工具栏"""
        self.toolbar = tk.Frame(self, bg='white', relief='raised', bd=1)
        self.toolbar.pack(fill=tk.X, side=tk.TOP, padx=0, pady=(0, 12))
        
        # 操作按钮组
        left_frame = tk.Frame(self.toolbar, bg='white')
        left_frame.pack(side=tk.LEFT, padx=15, pady=8)
        
        button_style = {
            'bg': 'white',
            'fg': '#1890ff',
            'font': ('Microsoft YaHei', 10, 'bold'),
            'relief': 'raised',
            'bd': 2,
            'cursor': 'hand2',
            'height': 1,
            'padx': 12,
            'pady': 6
        }
        
        hover_style = {'bg': '#1890ff', 'fg': 'white'}
        
        # ① 新增居民按钮
        self.add_btn = tk.Button(left_frame, text="➕ 新增居民", 
                                **button_style,
                                command=self._on_add)
        self.add_btn.pack(side=tk.LEFT, padx=3)
        self._bind_hover_effect(self.add_btn, hover_style, button_style)
        
        # ② 查询居民按钮
        self.search_btn = tk.Button(left_frame, text="🔍 查询居民", 
                                   **button_style,
                                   command=self._on_search)
        self.search_btn.pack(side=tk.LEFT, padx=3)
        self._bind_hover_effect(self.search_btn, hover_style, button_style)
        

        
        # 右侧刷新按钮
        right_frame = tk.Frame(self.toolbar, bg='white')
        right_frame.pack(side=tk.RIGHT, padx=15, pady=8)
        
        # 刷新按钮
        self.refresh_btn = tk.Button(right_frame, text="🔄 刷新", 
                                    bg='white', fg='#52c41a',
                                    font=('Microsoft YaHei', 9, 'bold'),
                                    relief='raised', bd=1,
                                    cursor='hand2',
                                    command=self._on_refresh)
        self.refresh_btn.pack(side=tk.RIGHT, padx=(10, 0))
        self._bind_hover_effect(self.refresh_btn, {'bg': '#52c41a', 'fg': 'white'}, 
                               {'bg': 'white', 'fg': '#52c41a'})
    
    def _bind_hover_effect(self, widget, hover_style, normal_style):
        """绑定鼠标悬停效果"""
        def on_enter(e):
            widget.config(**hover_style)
        
        def on_leave(e):
            widget.config(**normal_style)
        
        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)
    
    def _create_table(self):
        """创建居民信息表格"""
        # 表格标题
        table_title = tk.Label(self, text="居民信息列表", 
                              font=('Microsoft YaHei', 12, 'bold'),
                              bg='#f0f2f5',
                              fg='#262626')
        table_title.pack(anchor='w', pady=(0, 8))
        
        # 表格容器
        self.table_frame = tk.Frame(self, bg='white', relief='raised', bd=1)
        self.table_frame.pack(fill=tk.BOTH, expand=True, side=tk.TOP, pady=(0, 12))
        
        # 滚动条
        self.v_scroll = ttk.Scrollbar(self.table_frame, orient=tk.VERTICAL)
        self.h_scroll = ttk.Scrollbar(self.table_frame, orient=tk.HORIZONTAL)
        
        # 设置Treeview样式
        style = ttk.Style()
        style.configure("Treeview.Heading", 
                       font=('Microsoft YaHei', 10, 'bold'),
                       background='#fafafa',
                       foreground='#262626')
        style.configure("Treeview", 
                       font=('Microsoft YaHei', 9),
                       background='white',
                       foreground='#262626',
                       rowheight=25)
        
        style.map("Treeview", background=[('selected', "#177590")])
        
        # 创建表格
        self.tree = ttk.Treeview(
            self.table_frame,
            columns=("name", "id_card", "address"),
            show="headings",
            yscrollcommand=self.v_scroll.set,
            xscrollcommand=self.h_scroll.set,
            style="Treeview"
        )
        
        # 设置列标题
        self.tree.heading("name", text="姓名", anchor=tk.CENTER)
        self.tree.heading("id_card", text="身份证号", anchor=tk.CENTER)
        self.tree.heading("address", text="住址", anchor=tk.CENTER)
        
        # 设置列宽
        self.tree.column("name", width=120, minwidth=60, anchor=tk.CENTER)
        self.tree.column("id_card", width=200, minwidth=100, anchor=tk.CENTER)
        self.tree.column("address", width=320, minwidth=150, anchor=tk.CENTER)
        
        # 配置滚动条
        self.v_scroll.config(command=self.tree.yview)
        self.h_scroll.config(command=self.tree.xview)
        
        # 使用grid布局
        self.tree.grid(row=0, column=0, sticky='nsew')
        self.v_scroll.grid(row=0, column=1, sticky='ns')
        self.h_scroll.grid(row=1, column=0, sticky='ew', columnspan=2)
        
        # 配置grid权重
        self.table_frame.grid_rowconfigure(0, weight=1)
        self.table_frame.grid_columnconfigure(0, weight=1)
    
    def _create_pagination(self):
        """创建分页控件"""
        self.pagination_frame = tk.Frame(self, bg='#f0f2f5')
        self.pagination_frame.pack(fill=tk.X, pady=(5, 0))
        
        # 分页信息标签
        self.page_info_label = tk.Label(
            self.pagination_frame,
            text="第 1 页 / 共 1 页",
            bg='#f0f2f5',
            fg='#595959',
            font=('Microsoft YaHei', 9)
        )
        self.page_info_label.pack(side=tk.LEFT, padx=10)
        
        # 上一页按钮
        self.prev_btn = tk.Button(
            self.pagination_frame,
            text="◀ 上一页",
            bg='white',
            fg='#1890ff',
            font=('Microsoft YaHei', 9),
            relief='raised',
            bd=1,
            cursor='hand2',
            command=self._prev_page
        )
        self.prev_btn.pack(side=tk.LEFT, padx=5)
        
        def on_prev_enter(e):
            self.prev_btn.config(bg='#f0f2f5')
        
        def on_prev_leave(e):
            self.prev_btn.config(bg='white')
        
        self.prev_btn.bind("<Enter>", on_prev_enter)
        self.prev_btn.bind("<Leave>", on_prev_leave)
        
        # 下一页按钮
        self.next_btn = tk.Button(
            self.pagination_frame,
            text="下一页 ▶",
            bg='white',
            fg='#1890ff',
            font=('Microsoft YaHei', 9),
            relief='raised',
            bd=1,
            cursor='hand2',
            command=self._next_page
        )
        self.next_btn.pack(side=tk.LEFT, padx=5)
        
        def on_next_enter(e):
            self.next_btn.config(bg='#f0f2f5')
        
        def on_next_leave(e):
            self.next_btn.config(bg='white')
        
        self.next_btn.bind("<Enter>", on_next_enter)
        self.next_btn.bind("<Leave>", on_next_leave)
    
    def _create_status_bar(self):
        """创建状态栏"""
        self.status_bar = tk.Label(self, text="就绪", 
                                  bg='#f0f2f5', fg='#595959',
                                  font=('Microsoft YaHei', 8),
                                  relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(fill=tk.X, pady=(5, 0))
    
    def _prev_page(self):
        """上一页"""
        if self.current_page > 1:
            self.current_page -= 1
            self._refresh_resident_table()
    
    def _next_page(self):
        """下一页"""
        if self.current_page < self.total_pages:
            self.current_page += 1
            self._refresh_resident_table()
    
    def _refresh_resident_table(self):
        """刷新居民表格"""
        if self.controller:
            if hasattr(self.controller, '_refresh_resident_table'):
                self.controller._refresh_resident_table()
    
    def set_controller(self, controller):
        """设置控制器"""
        self.controller = controller
    
    def update_table(self, residents: List[Resident], total_count: int = 0):
        """更新表格数据"""
        # 保存当前选择
        selected_items = self.tree.selection()
        selected_id = None
        if selected_items:
            selected_id = self.tree.item(selected_items[0])['values'][1]  # 身份证号作为唯一标识
        
        # 清空现有数据
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # 添加新数据
        for i, resident in enumerate(residents):
            item_id = self.tree.insert("", tk.END, values=(
                resident.name,
                resident.id_card,
                resident.address
            ))
            
            # 隔行变色效果
            if i % 2 == 0:
                self.tree.tag_configure('even', background="#eaeaea")
                self.tree.item(item_id, tags=('even',))
            
            # 恢复之前的选择
            if selected_id and resident.id_card == selected_id:
                self.tree.selection_set(item_id)
                self.tree.see(item_id)
        
        # 更新分页信息
        self.total_pages = max(1, (total_count + self.page_size - 1) // self.page_size)
        self.page_info_label.config(text=f"第 {self.current_page} 页 / 共 {self.total_pages} 页")
        
        # 更新按钮状态
        self.prev_btn.config(state=tk.NORMAL if self.current_page > 1 else tk.DISABLED)
        self.next_btn.config(state=tk.NORMAL if self.current_page < self.total_pages else tk.DISABLED)
        
        # 更新状态栏
        self.status_bar.config(text=f"共 {total_count} 条记录，当前显示 {len(residents)} 条")
    
    def _on_add(self):
        """新增按钮点击事件"""
        if self.controller:
            # 如果已有新增表单，先关闭
            if self.add_form and self.add_form.winfo_exists():
                self.add_form.destroy()
            
            # 创建新表单
            self.add_form = AddResidentForm(self.parent)
            self.add_form.set_confirm_callback(self.controller.handle_add_resident)
            self.add_form.set_import_callback(self.controller.handle_import_residents)
            
            # 绑定关闭事件
            self.add_form.protocol("WM_DELETE_WINDOW", self._on_add_form_close)
    
    def _on_add_form_close(self):
        """新增表单关闭时的处理"""
        if self.add_form:
            self.add_form.destroy()
            self.add_form = None
    
    def _on_search(self):
        """查询按钮点击事件"""
        if self.controller:
            # 如果已有查询表单，先关闭
            if self.search_form and self.search_form.winfo_exists():
                self.search_form.destroy()
            
            # 创建新表单
            self.search_form = SearchResidentForm(self.parent)
            self.search_form.set_confirm_callback(self.controller.handle_search_resident)
            
            # 绑定关闭事件
            self.search_form.protocol("WM_DELETE_WINDOW", self._on_search_form_close)
    
    def _on_search_form_close(self):
        """查询表单关闭时的处理"""
        if self.search_form:
            self.search_form.destroy()
            self.search_form = None
    
    def _on_import(self):
        """导入按钮点击事件"""
        if self.controller:
            # 如果已有导入表单，先关闭
            if self.import_form and self.import_form.winfo_exists():
                self.import_form.destroy()
            
            # 创建新表单
            self.import_form = ImportResidentForm(self.parent)
            self.import_form.set_confirm_callback(self.controller.handle_import_residents)
            
            # 绑定关闭事件
            self.import_form.protocol("WM_DELETE_WINDOW", self._on_import_form_close)
    
    def _on_import_form_close(self):
        """导入表单关闭时的处理"""
        if self.import_form:
            self.import_form.destroy()
            self.import_form = None
    
    def _on_refresh(self):
        """刷新按钮点击事件"""
        self.refresh_btn.config(state=tk.DISABLED)
        self._refresh_resident_table()
        self.status_bar.config(text="刷新完成")
        self.after(1000, lambda: self.refresh_btn.config(state=tk.NORMAL))
    
    def cleanup(self):
        """清理资源"""
        # 关闭所有表单
        for form_name in ['add_form', 'search_form', 'import_form']:
            form = getattr(self, form_name, None)
            if form and form.winfo_exists():
                form.destroy()
                setattr(self, form_name, None)

class AddResidentForm(tk.Toplevel):
    """新增居民表单"""
    
    def __init__(self, parent):
        super().__init__(parent)
        self.title("新增居民信息")
        self.geometry("600x550")
        self.configure(bg='#f0f2f5')
        self.resizable(False, False)
        
        # 添加模态窗口设置
        self.transient(parent)
        self.grab_set()
        
        self.confirm_callback = None
        self.import_callback = None

        self._create_widgets()
        self._center_window()
    
    def _create_widgets(self):
        """创建表单组件"""
        # 标题区域
        title_frame = tk.Frame(self, bg='#2c3e50')
        title_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(title_frame, text="➕ 新增居民信息", 
                font=('Microsoft YaHei', 16, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=12)
        
        # 主框架
        main_frame = tk.Frame(self, bg='#f0f2f5', padx=20, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 单个新增区域
        single_frame = tk.LabelFrame(main_frame, text=" 单个新增 ", 
                                    font=('Microsoft YaHei', 11, 'bold'),
                                    bg='#f0f2f5', fg='#262626',
                                    relief='solid', bd=1)
        single_frame.pack(fill=tk.X, pady=(0, 15))
        
        # 姓名输入
        tk.Label(single_frame, text="姓名*:", 
                bg='#f0f2f5', fg='#262626',
                font=('Microsoft YaHei', 10)).grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        self.name_entry = tk.Entry(single_frame, width=35,
                                  font=('Microsoft YaHei', 9),
                                  relief='solid', bd=1)
        self.name_entry.grid(row=0, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 身份证号输入
        tk.Label(single_frame, text="身份证号*:", 
                bg='#f0f2f5', fg='#262626',
                font=('Microsoft YaHei', 10)).grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        self.id_card_entry = tk.Entry(single_frame, width=35,
                                     font=('Microsoft YaHei', 9),
                                     relief='solid', bd=1)
        self.id_card_entry.grid(row=1, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 住址输入
        tk.Label(single_frame, text="住址*:", 
                bg='#f0f2f5', fg='#262626',
                font=('Microsoft YaHei', 10)).grid(row=2, column=0, sticky=tk.W, padx=10, pady=10)
        self.address_entry = tk.Entry(single_frame, width=35,
                                     font=('Microsoft YaHei', 9),
                                     relief='solid', bd=1)
        self.address_entry.grid(row=2, column=1, sticky=tk.W, padx=10, pady=10)
        
        # 批量导入区域
        import_frame = tk.LabelFrame(main_frame, text=" 批量导入 ", 
                                     font=('Microsoft YaHei', 11, 'bold'),
                                     bg='#f0f2f5', fg='#262626',
                                     relief='solid', bd=1)
        import_frame.pack(fill=tk.X, pady=(0, 20))
        
        # 导入提示
        import_tip = tk.Label(import_frame, 
                             text="支持CSV格式文件，包含'姓名'、'身份证号'、'住址'三列",
                             bg='#f0f2f5', fg='#595959',
                             font=('Microsoft YaHei', 9))
        import_tip.pack(pady=15)
        
        # 按钮框架
        btn_frame = tk.Frame(main_frame, bg='#f0f2f5')
        btn_frame.pack(pady=(10, 0))
        
        # 确认按钮
        self.confirm_btn = tk.Button(btn_frame, text="确认新增", 
                                    bg='#1890ff', fg='white',
                                    font=('Microsoft YaHei', 10, 'bold'),
                                    relief='raised', bd=2,
                                    cursor='hand2',
                                    command=self._on_confirm)
        self.confirm_btn.grid(row=0, column=0, padx=10)
        
        def on_confirm_enter(e):
            self.confirm_btn.config(bg='#40a9ff')
        
        def on_confirm_leave(e):
            self.confirm_btn.config(bg='#1890ff')
        
        self.confirm_btn.bind("<Enter>", on_confirm_enter)
        self.confirm_btn.bind("<Leave>", on_confirm_leave)
        
        # 批量导入按钮
        self.import_btn = tk.Button(btn_frame, text="批量导入CSV", 
                                   bg='#52c41a', fg='white',
                                   font=('Microsoft YaHei', 10, 'bold'),
                                   relief='raised', bd=2,
                                   cursor='hand2',
                                   command=self._on_import)
        self.import_btn.grid(row=0, column=1, padx=10)
        
        def on_import_enter(e):
            self.import_btn.config(bg='#73d13d')
        
        def on_import_leave(e):
            self.import_btn.config(bg='#52c41a')
        
        self.import_btn.bind("<Enter>", on_import_enter)
        self.import_btn.bind("<Leave>", on_import_leave)
        
        # 取消按钮
        self.cancel_btn = tk.Button(btn_frame, text="取消", 
                                   bg='white', fg='#595959',
                                   font=('Microsoft YaHei', 10),
                                   relief='raised', bd=1,
                                   command=self.destroy)
        self.cancel_btn.grid(row=0, column=2, padx=10)
        
        def on_cancel_enter(e):
            self.cancel_btn.config(bg='#f5f5f5')
        
        def on_cancel_leave(e):
            self.cancel_btn.config(bg='white')
        
        self.cancel_btn.bind("<Enter>", on_cancel_enter)
        self.cancel_btn.bind("<Leave>", on_cancel_leave)
    
    def _center_window(self):
        """窗口居中显示"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'+{x}+{y}')
    
    def set_confirm_callback(self, callback):
        """设置确认回调函数"""
        self.confirm_callback = callback
    
    def set_import_callback(self, callback):
        """设置导入回调函数"""
        self.import_callback = callback

    def _on_confirm(self):
        """确认按钮点击事件"""
        name = self.name_entry.get().strip()
        id_card = self.id_card_entry.get().strip()
        address = self.address_entry.get().strip()
        
        # 验证
        if not name:
            self._show_modal_warning("姓名不能为空")
            self.name_entry.focus_set()
            return
        
        if not id_card:
            self._show_modal_warning("身份证号不能为空")
            self.id_card_entry.focus_set()
            return
        
        if len(id_card) != 18:
            self._show_modal_warning("身份证号必须是18位")
            self.id_card_entry.focus_set()
            return
        
        if not address:
            self._show_modal_warning("住址不能为空")
            self.address_entry.focus_set()
            return
        
        if self.confirm_callback:
            try:
                self.confirm_callback(name, id_card, address)
                self.destroy()
            except Exception as e:
                self._show_modal_error(f"新增居民失败: {str(e)}")
    
    def _on_import(self):
        """导入按钮点击事件"""
        if self.import_callback:
            self.import_callback()
            # 导入后不关闭当前窗口

    def _show_modal_warning(self, message):
        """显示模态警告窗口"""
        warning_window = tk.Toplevel(self)
        warning_window.title("输入错误")
        warning_window.geometry("350x120")
        warning_window.configure(bg='#f0f2f5')
        warning_window.transient(self)
        warning_window.grab_set()
        
        # 居中显示
        warning_window.update_idletasks()
        x = (warning_window.winfo_screenwidth() - warning_window.winfo_width()) // 2
        y = (warning_window.winfo_screenheight() - warning_window.winfo_height()) // 2
        warning_window.geometry(f"+{x}+{y}")
        
        # 添加警告内容
        tk.Label(warning_window, text=message, 
                font=('Microsoft YaHei', 11), 
                bg='#f0f2f5', fg='red').pack(expand=True)
        
        # 确认按钮
        tk.Button(warning_window, text="确定", 
                bg='#1890ff', fg='white',
                command=warning_window.destroy).pack(pady=10)

    def _show_modal_error(self, message):
        """显示模态错误窗口"""
        error_window = tk.Toplevel(self)
        error_window.title("新增失败")
        error_window.geometry("400x120")
        error_window.configure(bg='#f0f2f5')
        error_window.transient(self)
        error_window.grab_set()
        
        # 居中显示
        error_window.update_idletasks()
        x = (error_window.winfo_screenwidth() - error_window.winfo_width()) // 2
        y = (error_window.winfo_screenheight() - error_window.winfo_height()) // 2
        error_window.geometry(f"+{x}+{y}")
        
        # 添加错误内容
        tk.Label(error_window, text=message, 
                font=('Microsoft YaHei', 11), 
                bg='#f0f2f5', fg='red').pack(expand=True)
        
        # 确认按钮
        tk.Button(error_window, text="确定", 
                bg='#1890ff', fg='white',
                command=error_window.destroy).pack(pady=10)

class SearchResidentForm(tk.Toplevel):
    """查询居民表单"""
    
    def __init__(self, parent):
        super().__init__(parent)
        self.title("查询居民信息")
        self.geometry("500x320")
        self.configure(bg='#f0f2f5')
        self.resizable(False, False)
        
        # 添加模态窗口设置
        self.transient(parent)
        self.grab_set()
        
        self.confirm_callback = None
        
        self._create_widgets()
        self._center_window()
    
    def _create_widgets(self):
        """创建表单组件"""
        # 标题区域
        title_frame = tk.Frame(self, bg='#2c3e50')
        title_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(title_frame, text="🔍 查询居民信息", 
                font=('Microsoft YaHei', 16, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=12)
        
        # 主框架
        main_frame = tk.Frame(self, bg='#f0f2f5', padx=20, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 查询方式选择
        tk.Label(main_frame, text="查询方式:", 
                bg='#f0f2f5', fg='#262626',
                font=('Microsoft YaHei', 10)).grid(row=0, column=0, sticky=tk.W, pady=15)
        
        self.search_type = tk.StringVar(value="name")
        
        radio_frame = tk.Frame(main_frame, bg='#f0f2f5')
        radio_frame.grid(row=0, column=1, sticky=tk.W, pady=15)
        
        name_radio = tk.Radiobutton(radio_frame, text="按姓名", 
                                   variable=self.search_type, value="name",
                                   bg='#f0f2f5', fg='#262626',
                                   font=('Microsoft YaHei', 9),
                                   selectcolor='#f0f2f5')
        name_radio.pack(side=tk.LEFT, padx=(0, 20))
        
        id_radio = tk.Radiobutton(radio_frame, text="按身份证号", 
                                 variable=self.search_type, value="id_card",
                                 bg='#f0f2f5', fg='#262626',
                                 font=('Microsoft YaHei', 9),
                                 selectcolor='#f0f2f5')
        id_radio.pack(side=tk.LEFT)
        
        # 关键字输入
        tk.Label(main_frame, text="关键字*:", 
                bg='#f0f2f5', fg='#262626',
                font=('Microsoft YaHei', 10)).grid(row=1, column=0, sticky=tk.W, pady=15)
        
        self.keyword_entry = tk.Entry(main_frame, width=35,
                                     font=('Microsoft YaHei', 9),
                                     relief='solid', bd=1)
        self.keyword_entry.grid(row=1, column=1, sticky=tk.W, pady=15)
        self.keyword_entry.focus_set()
        
        # 提示信息
        tk.Label(main_frame, 
                text="提示：支持模糊查询，不区分大小写",
                bg='#f0f2f5', fg='#595959',
                font=('Microsoft YaHei', 8)).grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=(0, 20))
        
        # 按钮框架
        btn_frame = tk.Frame(main_frame, bg='#f0f2f5')
        btn_frame.grid(row=3, column=0, columnspan=2, pady=(10, 0))
        
        # 查询按钮
        self.confirm_btn = tk.Button(btn_frame, text="开始查询", 
                                    bg='#1890ff', fg='white',
                                    font=('Microsoft YaHei', 10, 'bold'),
                                    relief='raised', bd=2,
                                    cursor='hand2',
                                    command=self._on_confirm)
        self.confirm_btn.grid(row=0, column=0, padx=10)
        
        def on_confirm_enter(e):
            self.confirm_btn.config(bg='#40a9ff')
        
        def on_confirm_leave(e):
            self.confirm_btn.config(bg='#1890ff')
        
        self.confirm_btn.bind("<Enter>", on_confirm_enter)
        self.confirm_btn.bind("<Leave>", on_confirm_leave)
        
        # 取消按钮
        self.cancel_btn = tk.Button(btn_frame, text="取消", 
                                   bg='white', fg='#595959',
                                   font=('Microsoft YaHei', 10),
                                   relief='raised', bd=1,
                                   command=self.destroy)
        self.cancel_btn.grid(row=0, column=1, padx=10)
        
        def on_cancel_enter(e):
            self.cancel_btn.config(bg='#f5f5f5')
        
        def on_cancel_leave(e):
            self.cancel_btn.config(bg='white')
        
        self.cancel_btn.bind("<Enter>", on_cancel_enter)
        self.cancel_btn.bind("<Leave>", on_cancel_leave)
        
        # 绑定回车键
        self.keyword_entry.bind('<Return>', lambda e: self._on_confirm())
    
    def _center_window(self):
        """窗口居中显示"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'+{x}+{y}')
    
    def set_confirm_callback(self, callback):
        """设置确认回调函数"""
        self.confirm_callback = callback
    
    def _on_confirm(self):
        """确认按钮点击事件"""
        search_type = self.search_type.get()
        keyword = self.keyword_entry.get().strip()
        
        if not keyword:
            self._show_modal_warning("请输入查询关键字")
            self.keyword_entry.focus_set()
            return
        
        if self.confirm_callback:
            self.confirm_callback(search_type, keyword)
            self.destroy()
    
    def _show_modal_warning(self, message):
        """显示模态警告窗口"""
        warning_window = tk.Toplevel(self)
        warning_window.title("输入错误")
        warning_window.geometry("350x120")
        warning_window.configure(bg='#f0f2f5')
        warning_window.transient(self)
        warning_window.grab_set()
        
        # 居中显示
        warning_window.update_idletasks()
        x = (warning_window.winfo_screenwidth() - warning_window.winfo_width()) // 2
        y = (warning_window.winfo_screenheight() - warning_window.winfo_height()) // 2
        warning_window.geometry(f"+{x}+{y}")
        
        # 添加警告内容
        tk.Label(warning_window, text=message, 
                font=('Microsoft YaHei', 11), 
                bg='#f0f2f5', fg='red').pack(expand=True)
        
        # 确认按钮
        tk.Button(warning_window, text="确定", 
                bg='#1890ff', fg='white',
                command=warning_window.destroy).pack(pady=10)

class ImportResidentForm(tk.Toplevel):
    """导入居民表单"""
    
    def __init__(self, parent):
        super().__init__(parent)
        self.title("导入居民信息")
        self.geometry("500x300")
        self.configure(bg='#f0f2f5')
        self.resizable(False, False)
        
        # 添加模态窗口设置
        self.transient(parent)
        self.grab_set()
        
        self.confirm_callback = None
        self.selected_file = None
        
        self._create_widgets()
        self._center_window()
    
    def _create_widgets(self):
        """创建表单组件"""
        # 标题区域
        title_frame = tk.Frame(self, bg='#2c3e50')
        title_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(title_frame, text="📁 导入居民信息", 
                font=('Microsoft YaHei', 16, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=12)
        
        # 主框架
        main_frame = tk.Frame(self, bg='#f0f2f5', padx=20, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 文件选择区域
        tk.Label(main_frame, text="选择CSV文件*:", 
                bg='#f0f2f5', fg='#262626',
                font=('Microsoft YaHei', 10)).grid(row=0, column=0, sticky=tk.W, pady=15)
        
        self.file_path_var = tk.StringVar()
        self.file_entry = tk.Entry(main_frame, textvariable=self.file_path_var, 
                                  width=30, state="readonly",
                                  font=('Microsoft YaHei', 9),
                                  relief='solid', bd=1)
        self.file_entry.grid(row=0, column=1, sticky=tk.W, pady=15)
        
        self.browse_btn = tk.Button(main_frame, text="浏览", 
                                   bg='#1890ff', fg='white',
                                   font=('Microsoft YaHei', 9),
                                   relief='raised', bd=1,
                                   cursor='hand2',
                                   command=self._browse_file)
        self.browse_btn.grid(row=0, column=2, padx=(10, 0), pady=15)
        
        def on_browse_enter(e):
            self.browse_btn.config(bg='#40a9ff')
        
        def on_browse_leave(e):
            self.browse_btn.config(bg='#1890ff')
        
        self.browse_btn.bind("<Enter>", on_browse_enter)
        self.browse_btn.bind("<Leave>", on_browse_leave)
        
        # 文件格式提示
        tip_frame = tk.Frame(main_frame, bg='#f0f2f5')
        tip_frame.grid(row=1, column=0, columnspan=3, sticky=tk.W, pady=(0, 20))
        
        tk.Label(tip_frame, text="CSV文件格式要求：", 
                bg='#f0f2f5', fg='#595959',
                font=('Microsoft YaHei', 9)).pack(anchor='w')
        tk.Label(tip_frame, text="1. 包含'姓名'、'身份证号'、'住址'三列", 
                bg='#f0f2f5', fg='#595959',
                font=('Microsoft YaHei', 8)).pack(anchor='w')
        tk.Label(tip_frame, text="2. 每行一条记录，列之间用逗号分隔", 
                bg='#f0f2f5', fg='#595959',
                font=('Microsoft YaHei', 8)).pack(anchor='w')
        tk.Label(tip_frame, text="3. 文件编码建议使用UTF-8", 
                bg='#f0f2f5', fg='#595959',
                font=('Microsoft YaHei', 8)).pack(anchor='w')
        
        # 按钮框架
        btn_frame = tk.Frame(main_frame, bg='#f0f2f5')
        btn_frame.grid(row=2, column=0, columnspan=3, pady=(10, 0))
        
        # 导入按钮
        self.confirm_btn = tk.Button(btn_frame, text="开始导入", 
                                    bg='#52c41a', fg='white',
                                    font=('Microsoft YaHei', 10, 'bold'),
                                    relief='raised', bd=2,
                                    cursor='hand2',
                                    command=self._on_confirm)
        self.confirm_btn.grid(row=0, column=0, padx=10)
        
        def on_confirm_enter(e):
            self.confirm_btn.config(bg='#73d13d')
        
        def on_confirm_leave(e):
            self.confirm_btn.config(bg='#52c41a')
        
        self.confirm_btn.bind("<Enter>", on_confirm_enter)
        self.confirm_btn.bind("<Leave>", on_confirm_leave)
        
        # 取消按钮
        self.cancel_btn = tk.Button(btn_frame, text="取消", 
                                   bg='white', fg='#595959',
                                   font=('Microsoft YaHei', 10),
                                   relief='raised', bd=1,
                                   command=self.destroy)
        self.cancel_btn.grid(row=0, column=1, padx=10)
        
        def on_cancel_enter(e):
            self.cancel_btn.config(bg='#f5f5f5')
        
        def on_cancel_leave(e):
            self.cancel_btn.config(bg='white')
        
        self.cancel_btn.bind("<Enter>", on_cancel_enter)
        self.cancel_btn.bind("<Leave>", on_cancel_leave)
    
    def _center_window(self):
        """窗口居中显示"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'+{x}+{y}')
    
    def _browse_file(self):
        """浏览文件"""
        from tkinter import filedialog
        file_path = filedialog.askopenfilename(
            title="选择居民信息CSV文件",
            filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")]
        )
        if file_path:
            self.file_path_var.set(file_path)
            self.selected_file = file_path
    
    def set_confirm_callback(self, callback):
        """设置确认回调函数"""
        self.confirm_callback = callback
    
    def _on_confirm(self):
        """确认按钮点击事件"""
        if not self.selected_file:
            self._show_modal_warning("请选择要导入的CSV文件!")
            return
        
        if self.confirm_callback:
            try:
                self.confirm_callback(self.selected_file)
                self.destroy()
            except Exception as e:
                self._show_modal_error(f"导入失败: {str(e)}")

    def _show_modal_warning(self, message):
        """显示模态警告窗口"""
        warning_window = tk.Toplevel(self)
        warning_window.title("输入错误")
        warning_window.geometry("350x120")
        warning_window.configure(bg='#f0f2f5')
        warning_window.transient(self)
        warning_window.grab_set()
        
        # 居中显示
        warning_window.update_idletasks()
        x = (warning_window.winfo_screenwidth() - warning_window.winfo_width()) // 2
        y = (warning_window.winfo_screenheight() - warning_window.winfo_height()) // 2
        warning_window.geometry(f"+{x}+{y}")
        
        # 添加警告内容
        tk.Label(warning_window, text=message, 
                font=('Microsoft YaHei', 11), 
                bg='#f0f2f5', fg='red').pack(expand=True)
        
        # 确认按钮
        tk.Button(warning_window, text="确定", 
                bg='#1890ff', fg='white',
                command=warning_window.destroy).pack(pady=10)

    def _show_modal_error(self, message):
        """显示模态错误窗口"""
        error_window = tk.Toplevel(self)
        error_window.title("导入失败")
        error_window.geometry("400x120")
        error_window.configure(bg='#f0f2f5')
        error_window.transient(self)
        error_window.grab_set()
        
        # 居中显示
        error_window.update_idletasks()
        x = (error_window.winfo_screenwidth() - error_window.winfo_width()) // 2
        y = (error_window.winfo_screenheight() - error_window.winfo_height()) // 2
        error_window.geometry(f"+{x}+{y}")
        
        # 添加错误内容
        tk.Label(error_window, text=message, 
                font=('Microsoft YaHei', 11), 
                bg='#f0f2f5', fg='red').pack(expand=True)
        
        # 确认按钮
        tk.Button(error_window, text="确定", 
                bg='#1890ff', fg='white',
                command=error_window.destroy).pack(pady=10)