import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from typing import List, Dict
from src.core.repair_management.repair_model import Repair

class RepairMainView(tk.Frame):
    """报修管理主界面"""
    
    def __init__(self, parent, is_resident_mode=False, resident_info=None):
        super().__init__(parent)
        self.parent = parent
        self.is_resident_mode = is_resident_mode
        self.resident_info = resident_info
        self.configure(bg='#f0f2f5')
        self.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # 窗口引用管理
        self.add_form = None
        self.update_form = None
        self.query_form = None
        
        # 1. 工具栏 - 根据模式调整
        self._create_toolbar()
        
        # 2. 报修列表表格
        self._create_table()
        
        # 控制器绑定
        self.controller = None
        
        # 状态栏
        self._create_status_bar()
        
        # 如果是居民模式，更新标题
        if is_resident_mode and resident_info:
            self._update_title_for_resident(resident_info)

    def _update_title_for_resident(self, resident_info):
        """为居民模式更新标题"""
        # 更新表格标题
        if hasattr(self, 'table_title'):
            resident_name = resident_info.get('name', '居民')
            self.table_title.config(text=f"我的报修记录 - {resident_name}")

    def set_resident_mode(self, resident_info):
        """设置为居民模式"""
        self.is_resident_mode = True
        self.resident_info = resident_info
        self._update_title_for_resident(resident_info)
        
        # 居民模式下，更新"新增报修"按钮的文本和提示
        if hasattr(self, 'add_btn'):
            self.add_btn.config(text="➕ 我要报修")
            # 更新工具提示
            self._update_tooltip(self.add_btn, "创建新的报修申请")
    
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
        
        # ① 新增报修按钮 - 居民和管理员都能看到，但行为不同
        self.add_btn = tk.Button(left_frame, text="➕ 新增报修", 
                                **button_style,
                                command=self.on_add_click)
        self.add_btn.pack(side=tk.LEFT, padx=3)
        self._bind_hover_effect(self.add_btn, hover_style, button_style)
        
        
        # ③ 查询报修按钮 - 居民模式下隐藏
        if not self.is_resident_mode:
            self.query_btn = tk.Button(left_frame, text="🔍 查询报修", 
                                      **button_style,
                                      command=self.on_query_click)
            self.query_btn.pack(side=tk.LEFT, padx=3)
            self._bind_hover_effect(self.query_btn, hover_style, button_style)
        
        # 右侧刷新按钮
        right_frame = tk.Frame(self.toolbar, bg='white')
        right_frame.pack(side=tk.RIGHT, padx=15, pady=8)
        
        # 刷新按钮
        self.refresh_btn = tk.Button(right_frame, text="🔄 刷新", 
                                    bg='white', fg='#52c41a',
                                    font=('Microsoft YaHei', 9, 'bold'),
                                    relief='raised', bd=1,
                                    cursor='hand2',
                                    command=self._refresh_data)
        self.refresh_btn.pack(side=tk.RIGHT, padx=(10, 0))
        self._bind_hover_effect(self.refresh_btn, {'bg': '#52c41a', 'fg': 'white'}, 
                               {'bg': 'white', 'fg': '#52c41a'})
        
    def on_add_click(self):
        """新增报修点击事件"""
        if self.controller:
            # 居民模式：使用简化表单
            if self.is_resident_mode:
                if hasattr(self.controller, 'open_simple_add_repair_form'):
                    self.controller.open_simple_add_repair_form()
                elif hasattr(self.controller, 'handle_resident_add_repair'):
                    # 如果没有简化表单方法，打开标准表单但自动填充居民信息
                    if self.add_form and self.add_form.winfo_exists():
                        self.add_form.destroy()
                    
                    self.add_form = AddRepairForm(self.parent)
                    self.add_form.set_confirm_callback(self.controller.handle_add_repair)
                    
                    # 如果控制器有居民信息，自动填充
                    if hasattr(self.controller, 'current_resident_id_card') and self.controller.current_resident_id_card:
                        self.add_form.id_card_var.set(self.controller.current_resident_id_card)
                        self.add_form.id_card_entry.config(state='readonly')
                    
                    self.add_form.protocol("WM_DELETE_WINDOW", self._on_add_form_close)
            else:
                # 管理员模式：使用标准表单
                if self.add_form and self.add_form.winfo_exists():
                    self.add_form.destroy()
                
                self.add_form = AddRepairForm(self.parent)
                self.add_form.set_confirm_callback(self.controller.handle_add_repair)
                
                self.add_form.protocol("WM_DELETE_WINDOW", self._on_add_form_close)
    
    def _update_tooltip(self, widget, text):
        """更新工具提示 - 修复版本"""

        widget.unbind("<Enter>")
        widget.unbind("<Leave>")
        
        # 重新创建工具提示
        self._create_tooltip(widget, text)
    
    def _create_tooltip(self, widget, text):
        """创建工具提示"""
        tooltip = None
        
        def show_tooltip(event):
            nonlocal tooltip
            x, y, _, _ = widget.bbox("insert")
            x += widget.winfo_rootx() + 25
            y += widget.winfo_rooty() + 25
            
            tooltip = tk.Toplevel(widget)
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{x}+{y}")
            
            label = tk.Label(tooltip, text=text, 
                           justify='left',
                           background="#ffffe0", 
                           relief='solid', 
                           borderwidth=1,
                           font=("Microsoft YaHei", 8))
            label.pack()
            
            tooltip.after(3000, hide_tooltip)
        
        def hide_tooltip():
            nonlocal tooltip
            if tooltip:
                tooltip.destroy()
                tooltip = None
        
        widget.bind("<Enter>", show_tooltip)
        widget.bind("<Leave>", lambda e: hide_tooltip())
    
    def _bind_hover_effect(self, widget, hover_style, normal_style):
        """绑定鼠标悬停效果"""
        def on_enter(e):
            widget.config(**hover_style)
        
        def on_leave(e):
            widget.config(**normal_style)
        
        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)
    
    def _create_table(self):
        """创建报修列表表格"""
        # 表格标题
        table_title = tk.Label(self, text="报修列表", 
                              font=('Microsoft YaHei', 12, 'bold'),
                              bg='#f0f2f5',
                              fg='#262626')
        table_title.pack(anchor='w', pady=(0, 8))
        
        # 表格容器
        self.table_frame = tk.Frame(self, bg='white', relief='raised', bd=1)
        self.table_frame.pack(fill=tk.BOTH, expand=True, side=tk.TOP, pady=(0, 12))
        
        # 滚动条
        self.scrollbar_y = ttk.Scrollbar(self.table_frame, orient=tk.VERTICAL)
        self.scrollbar_x = ttk.Scrollbar(self.table_frame, orient=tk.HORIZONTAL)
        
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
        
        # 表格定义
        self.columns = ["repair_no", "name", "id_card", "content", "status", "create_time"]
        self.repair_table = ttk.Treeview(
            self.table_frame,
            columns=self.columns,
            show="headings",
            yscrollcommand=self.scrollbar_y.set,
            xscrollcommand=self.scrollbar_x.set,
            style="Treeview"
        )
        
        # 配置表格列
        self._config_table_columns()
        
        # 配置滚动条
        self.scrollbar_y.config(command=self.repair_table.yview)
        self.scrollbar_x.config(command=self.repair_table.xview)
        
        # 使用grid布局
        self.repair_table.grid(row=0, column=0, sticky='nsew')
        self.scrollbar_y.grid(row=0, column=1, sticky='ns')
        self.scrollbar_x.grid(row=1, column=0, sticky='ew', columnspan=2)
        
        # 配置grid权重
        self.table_frame.grid_rowconfigure(0, weight=1)
        self.table_frame.grid_columnconfigure(0, weight=1)
    
    def _config_table_columns(self):
        """配置表格列"""
        column_config = [
            ("repair_no", "报修单号", 180, tk.CENTER),
            ("name", "居民姓名", 120, tk.CENTER),
            ("id_card", "身份证号", 180, tk.CENTER),
            ("content", "报修内容", 300, tk.CENTER),
            ("status", "状态", 100, tk.CENTER),
            ("create_time", "创建时间", 160, tk.CENTER)
        ]
        
        for col_id, heading, width, anchor in column_config:
            self.repair_table.heading(col_id, text=heading, anchor=anchor)
            self.repair_table.column(col_id, width=width, minwidth=width//2, anchor=anchor)
    
    def _create_status_bar(self):
        """创建状态栏"""
        self.status_bar = tk.Label(self, text="就绪", 
                                  bg='#f0f2f5', fg='#595959',
                                  font=('Microsoft YaHei', 8),
                                  relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(fill=tk.X, pady=(5, 0))
    
    def set_controller(self, controller):
        self.controller = controller
    
    def on_add_click(self):
        if self.controller:
            # 如果已有表单，先关闭
            if self.add_form and self.add_form.winfo_exists():
                self.add_form.destroy()
            
            self.add_form = AddRepairForm(self.parent)
            self.add_form.set_confirm_callback(self.controller.handle_add_repair)
            
            # 绑定关闭事件
            self.add_form.protocol("WM_DELETE_WINDOW", self._on_add_form_close)
    
    def _on_add_form_close(self):
        """新增表单关闭时的处理"""
        if self.add_form:
            self.add_form.destroy()
            self.add_form = None
    
    def on_update_click(self):
        selected_items = self.repair_table.selection()
        if not selected_items:
            messagebox.showwarning("操作提示", "请先在表格中选中要更新的报修单")
            return
        
        repair_no = self.repair_table.item(selected_items[0])["values"][0]
        
        if self.controller:
            # 如果已有表单，先关闭
            if self.update_form and self.update_form.winfo_exists():
                self.update_form.destroy()
            
            self.update_form = UpdateStatusForm(self.parent, repair_no)
            self.controller.prepare_update_status(repair_no, self.update_form)
            
            # 绑定关闭事件
            self.update_form.protocol("WM_DELETE_WINDOW", self._on_update_form_close)
    
    def _on_update_form_close(self):
        """更新表单关闭时的处理"""
        if self.update_form:
            self.update_form.destroy()
            self.update_form = None
    
    def on_query_click(self):
        if self.controller:
            # 如果已有表单，先关闭
            if self.query_form and self.query_form.winfo_exists():
                self.query_form.destroy()
            
            self.query_form = QueryRepairForm(self.parent)
            self.query_form.set_confirm_callback(self.controller.handle_query_repair)
            
            # 绑定关闭事件
            self.query_form.protocol("WM_DELETE_WINDOW", self._on_query_form_close)
    
    def _on_query_form_close(self):
        """查询表单关闭时的处理"""
        if self.query_form:
            self.query_form.destroy()
            self.query_form = None
    
    def clear_table(self):
        for item in self.repair_table.get_children():
            self.repair_table.delete(item)
    
    def update_table(self, repair_list: List[Dict[str, str]]):
        """更新表格数据"""
        # 保存当前选择
        selected_items = self.repair_table.selection()
        selected_id = None
        if selected_items:
            selected_id = self.repair_table.item(selected_items[0])['values'][0]
        
        # 清空现有数据
        self.clear_table()
        
        # 插入新数据
        for repair in repair_list:
            item_id = self.repair_table.insert(
                "", tk.END, values=(
                    repair["repair_no"],
                    repair["name"],
                    repair["id_card"],
                    repair["content"],
                    repair["status"],
                    repair["create_time"]
                )
            )
            
            # 根据状态设置行颜色
            status = repair.get("status", "")
            if status == "待受理":
                self.repair_table.tag_configure('待受理', background="#FFE9E9")
                self.repair_table.item(item_id, tags=('待受理',))
            elif status == "维修中":
                self.repair_table.tag_configure('维修中', background='#eeffdc')
                self.repair_table.item(item_id, tags=('维修中',))
            elif status == "已完成":
                self.repair_table.tag_configure('已完成', background="#e6f7ff")
                self.repair_table.item(item_id, tags=('已完成',))
            elif status == "已取消":
                self.repair_table.tag_configure('已取消', background="#D7D7D7")
                self.repair_table.item(item_id, tags=('已取消',))
            
            # 恢复之前的选择
            if selected_id and repair["repair_no"] == selected_id:
                self.repair_table.selection_set(item_id)
                self.repair_table.see(item_id)
        
        # 更新状态栏
        self.status_bar.config(text=f"共 {len(repair_list)} 条报修记录")
    
    def _refresh_data(self):
        """手动刷新数据"""
        if self.controller:
            self.refresh_btn.config(state=tk.DISABLED)
            if hasattr(self.controller, '_refresh_repair_table'):
                self.controller._refresh_repair_table()
            self.status_bar.config(text="刷新完成")
            self.after(1000, lambda: self.refresh_btn.config(state=tk.NORMAL))
    
    def cleanup(self):
        """清理资源"""
        # 关闭所有表单
        forms = [self.add_form, self.update_form, self.query_form]
        for form in forms:
            if form and form.winfo_exists():
                form.destroy()


class AddRepairForm(tk.Toplevel):
    """新增报修单表单"""
    
    def __init__(self, parent):
        super().__init__(parent)
        self.title("新增报修单")
        self.geometry("620x420")
        self.configure(bg='#f0f2f5')
        self.transient(parent)
        self.grab_set()
        self.resizable(False, False)
        
        # 标题区域
        title_frame = tk.Frame(self, bg='#2c3e50')
        title_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(title_frame, text="➕ 新增报修单", 
                font=('Microsoft YaHei', 16, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=12)
        
        # 表单容器
        self.form_frame = tk.Frame(self, bg='#f0f2f5')
        self.form_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # 1. 居民身份证号
        self._add_id_card_field(row=0)
        
        # 2. 报修内容
        self._add_content_field(row=1)
        
        # 3. 操作按钮
        self._add_form_buttons(row=2)
        
        self.confirm_callback = None
        
        # 窗口居中
        self._center_window()
    
    def _center_window(self):
        """窗口居中显示"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"+{x}+{y}")
    
    def _add_id_card_field(self, row: int):
        """添加身份证号输入字段"""
        self.id_card_label = tk.Label(self.form_frame, text="居民身份证号*:", 
                                     bg='#f0f2f5', fg='#262626',
                                     font=('Microsoft YaHei', 10))
        self.id_card_label.grid(row=row, column=0, sticky=tk.W, padx=5, pady=12)
        
        self.id_card_var = tk.StringVar()
        self.id_card_entry = tk.Entry(self.form_frame, textvariable=self.id_card_var, 
                                     width=35,
                                     font=('Microsoft YaHei', 9),
                                     relief='solid', bd=1)
        self.id_card_entry.grid(row=row, column=1, columnspan=2, padx=5, pady=12)
        self.id_card_entry.focus_set()
        
        self.id_card_hint = tk.Label(self.form_frame, 
                                    text="提示: 需关联已存在的居民",
                                    bg='#f0f2f5', fg='#666666',
                                    font=('Microsoft YaHei', 8))
        self.id_card_hint.grid(row=row, column=3, sticky=tk.W, padx=5)
    
    def _add_content_field(self, row: int):
        """添加报修内容输入字段"""
        self.content_label = tk.Label(self.form_frame, text="报修内容*（≤200字）:", 
                                     bg='#f0f2f5', fg='#262626',
                                     font=('Microsoft YaHei', 10))
        self.content_label.grid(row=row, column=0, sticky=tk.NW, padx=5, pady=8)
        
        self.content_text = tk.Text(self.form_frame, width=35, height=6, wrap=tk.WORD,
                                   font=('Microsoft YaHei', 9),
                                   relief='solid', bd=1)
        self.content_text.grid(row=row, column=1, columnspan=2, padx=5, pady=8)
        
        # 字数统计标签
        self.word_count_label = tk.Label(
            self.form_frame,
            text="当前字数: 0/200",
            bg='#f0f2f5', fg='#666666',
            font=('Microsoft YaHei', 8)
        )
        self.word_count_label.grid(row=row+1, column=1, sticky=tk.E, padx=5)
        
        # 绑定文本变化事件
        self.content_text.bind("<KeyRelease>", self._update_word_count)
    
    def _add_form_buttons(self, row: int):
        """添加表单操作按钮"""
        btn_container = tk.Frame(self.form_frame, bg='#f0f2f5')
        btn_container.grid(row=row, column=1, columnspan=2, pady=20)
        
        # 确认按钮
        self.confirm_btn = tk.Button(btn_container, text="确认新增", 
                                    bg='#1890ff', fg='white',
                                    font=('Microsoft YaHei', 10, 'bold'),
                                    relief='raised', bd=2,
                                    cursor='hand2',
                                    command=self.on_confirm)
        self.confirm_btn.grid(row=0, column=0, padx=15)
        
        def on_confirm_enter(e):
            self.confirm_btn.config(bg='#40a9ff')
        
        def on_confirm_leave(e):
            self.confirm_btn.config(bg='#1890ff')
        
        self.confirm_btn.bind("<Enter>", on_confirm_enter)
        self.confirm_btn.bind("<Leave>", on_confirm_leave)
        
        # 取消按钮
        self.cancel_btn = tk.Button(btn_container, text="取消", 
                                   bg='white', fg='#595959',
                                   font=('Microsoft YaHei', 10),
                                   relief='raised', bd=1,
                                   command=self.destroy)
        self.cancel_btn.grid(row=0, column=1, padx=15)
        
        def on_cancel_enter(e):
            self.cancel_btn.config(bg='#f5f5f5')
        
        def on_cancel_leave(e):
            self.cancel_btn.config(bg='white')
        
        self.cancel_btn.bind("<Enter>", on_cancel_enter)
        self.cancel_btn.bind("<Leave>", on_cancel_leave)
    
    def _update_word_count(self, event: tk.Event):
        """实时更新字数统计"""
        content = self.content_text.get("1.0", tk.END).strip()
        word_count = len(content)
        self.word_count_label.config(text=f"当前字数: {word_count}/200")
        
        # 字数超限时提示
        if word_count > 200:
            self.word_count_label.config(fg='#e74c3c')
        else:
            self.word_count_label.config(fg='#666666')
    
    def on_confirm(self):
        id_card = self.id_card_var.get().strip()
        content = self.content_text.get("1.0", tk.END).strip()
        
        # 输入校验
        if not id_card:
            self._show_modal_warning("居民身份证号不能为空")
            self.id_card_entry.focus()
            return
        
        if len(id_card) != 18:
            self._show_modal_warning("居民身份证号需为18位")
            self.id_card_entry.focus()
            return
        
        if not content:
            self._show_modal_warning("报修内容不能为空")
            self.content_text.focus()
            return
        
        if len(content) > 200:
            self._show_modal_warning("报修内容长度不能超过200字")
            self.content_text.focus()
            return
        
        if self.confirm_callback:
            try:
                self.confirm_callback(id_card, content)
                self.destroy()
            except Exception as e:
                self._show_modal_error(f"新增报修出错：{str(e)}")
    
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
    
    def set_confirm_callback(self, callback):
        self.confirm_callback = callback


class UpdateStatusForm(tk.Toplevel):
    """更新报修单状态表单"""
    
    def __init__(self, parent, repair_no: str):
        super().__init__(parent)
        self.title(f"更新报修单状态")
        self.geometry("520x320")
        self.configure(bg='#f0f2f5')
        self.transient(parent)
        self.grab_set()
        self.resizable(False, False)
        self.repair_no = repair_no
        
        # 标题区域
        title_frame = tk.Frame(self, bg='#2c3e50')
        title_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(title_frame, text="🔄 更新状态", 
                font=('Microsoft YaHei', 16, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=12)
        
        # 表单容器
        self.form_frame = tk.Frame(self, bg='#f0f2f5')
        self.form_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # 1. 报修单号 (只读)
        self._add_repair_no_field(row=0)
        
        # 2. 目标状态选择
        self._add_status_field(row=1)
        
        # 3. 操作按钮
        self._add_form_buttons(row=2)
        
        self.confirm_callback = None
        self.legal_statuses = []
        
        # 窗口居中
        self._center_window()
    
    def _center_window(self):
        """窗口居中显示"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"+{x}+{y}")
    
    def _add_repair_no_field(self, row: int):
        """添加报修单号字段"""
        self.no_label = tk.Label(self.form_frame, text="报修单号:", 
                                bg='#f0f2f5', fg='#262626',
                                font=('Microsoft YaHei', 10))
        self.no_label.grid(row=row, column=0, sticky=tk.W, padx=5, pady=12)
        
        self.no_var = tk.StringVar(value=self.repair_no)
        self.no_entry = tk.Entry(self.form_frame, textvariable=self.no_var, 
                                width=35,
                                font=('Microsoft YaHei', 9),
                                relief='solid', bd=1,
                                state='readonly',
                                readonlybackground='#f5f5f5')
        self.no_entry.grid(row=row, column=1, columnspan=2, padx=5, pady=12)
    
    def _add_status_field(self, row: int):
        """添加状态选择字段"""
        self.status_label = tk.Label(self.form_frame, text="目标状态*:", 
                                    bg='#f0f2f5', fg='#262626',
                                    font=('Microsoft YaHei', 10))
        self.status_label.grid(row=row, column=0, sticky=tk.W, padx=5, pady=12)
        
        self.status_var = tk.StringVar()
        self.status_combobox = ttk.Combobox(
            self.form_frame,
            textvariable=self.status_var,
            state="readonly",
            width=33,
            font=('Microsoft YaHei', 9)
        )
        self.status_combobox.grid(row=row, column=1, columnspan=2, padx=5, pady=12)
    
    def _add_form_buttons(self, row: int):
        """添加表单操作按钮"""
        btn_container = tk.Frame(self.form_frame, bg='#f0f2f5')
        btn_container.grid(row=row, column=1, columnspan=2, pady=20)
        
        # 确认按钮
        self.confirm_btn = tk.Button(btn_container, text="确认更新", 
                                    bg='#1890ff', fg='white',
                                    font=('Microsoft YaHei', 10, 'bold'),
                                    relief='raised', bd=2,
                                    cursor='hand2',
                                    command=self.on_confirm)
        self.confirm_btn.grid(row=0, column=0, padx=15)
        
        def on_confirm_enter(e):
            self.confirm_btn.config(bg='#40a9ff')
        
        def on_confirm_leave(e):
            self.confirm_btn.config(bg='#1890ff')
        
        self.confirm_btn.bind("<Enter>", on_confirm_enter)
        self.confirm_btn.bind("<Leave>", on_confirm_leave)
        
        # 取消按钮
        self.cancel_btn = tk.Button(btn_container, text="取消", 
                                   bg='white', fg='#595959',
                                   font=('Microsoft YaHei', 10),
                                   relief='raised', bd=1,
                                   command=self.destroy)
        self.cancel_btn.grid(row=0, column=1, padx=15)
        
        def on_cancel_enter(e):
            self.cancel_btn.config(bg='#f5f5f5')
        
        def on_cancel_leave(e):
            self.cancel_btn.config(bg='white')
        
        self.cancel_btn.bind("<Enter>", on_cancel_enter)
        self.cancel_btn.bind("<Leave>", on_cancel_leave)
    
    def set_legal_statuses(self, statuses: List[str]):
        self.legal_statuses = statuses
        self.status_combobox["values"] = statuses
        if statuses:
            self.status_combobox.current(0)
    
    def set_confirm_callback(self, callback):
        self.confirm_callback = callback
    
    def on_confirm(self):
        new_status = self.status_var.get()
        if not new_status or new_status not in self.legal_statuses:
            self._show_modal_warning(f"请选择合法状态: {self.legal_statuses}")
            return
        
        if self.confirm_callback:
            try:
                self.confirm_callback(self.repair_no, new_status)
                self.destroy()
            except Exception as e:
                self._show_modal_error(f"更新状态出错：{str(e)}")
    
    def _show_modal_warning(self, message):
        """显示模态警告窗口"""
        warning_window = tk.Toplevel(self)
        warning_window.title("选择错误")
        warning_window.geometry("400x120")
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
        error_window.title("更新失败")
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


class QueryRepairForm(tk.Toplevel):
    """查询报修单表单"""
    
    def __init__(self, parent):
        super().__init__(parent)
        self.title("查询报修单")
        self.geometry("520x320")
        self.configure(bg='#f0f2f5')
        self.transient(parent)
        self.grab_set()
        self.resizable(False, False)
        
        # 标题区域
        title_frame = tk.Frame(self, bg='#2c3e50')
        title_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(title_frame, text="🔍 查询报修", 
                font=('Microsoft YaHei', 16, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=12)
        
        # 表单容器
        self.form_frame = tk.Frame(self, bg='#f0f2f5')
        self.form_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # 1. 查询类型
        self._add_query_type_field(row=0)
        
        # 2. 查询条件
        self._add_condition_field(row=1)
        
        # 3. 操作按钮
        self._add_form_buttons(row=2)
        
        self.confirm_callback = None
        
        # 窗口居中
        self._center_window()
    
    def _center_window(self):
        """窗口居中显示"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"+{x}+{y}")
    
    def _add_query_type_field(self, row: int):
        """添加查询类型字段"""
        self.type_label = tk.Label(self.form_frame, text="查询类型*:", 
                                  bg='#f0f2f5', fg='#262626',
                                  font=('Microsoft YaHei', 10))
        self.type_label.grid(row=row, column=0, sticky=tk.W, padx=5, pady=15)
        
        # 框架
        radio_frame = tk.Frame(self.form_frame, bg='#f0f2f5')
        radio_frame.grid(row=row, column=1, columnspan=2, sticky=tk.W, padx=5, pady=15)
        
        self.type_var = tk.StringVar(value="status")
        
        # 按居民身份证号
        self.id_card_radio = tk.Radiobutton(
            radio_frame,
            text="按居民身份证号",
            variable=self.type_var,
            value="id_card",
            command=self._switch_query_condition,
            bg='#f0f2f5', fg='#262626',
            font=('Microsoft YaHei', 9),
            selectcolor='#f0f2f5'
        )
        self.id_card_radio.pack(side=tk.LEFT, padx=(0, 20))
        
        # 按状态
        self.status_radio = tk.Radiobutton(
            radio_frame,
            text="按状态",
            variable=self.type_var,
            value="status",
            command=self._switch_query_condition,
            bg='#f0f2f5', fg='#262626',
            font=('Microsoft YaHei', 9),
            selectcolor='#f0f2f5'
        )
        self.status_radio.pack(side=tk.LEFT)
    
    def _add_condition_field(self, row: int):
        """添加查询条件字段"""
        self.condition_label = tk.Label(self.form_frame, text="查询条件*:", 
                                       bg='#f0f2f5', fg='#262626',
                                       font=('Microsoft YaHei', 10))
        self.condition_label.grid(row=row, column=0, sticky=tk.W, padx=5, pady=12)
        
        self.condition_var = tk.StringVar()
        
        # 身份证号输入框
        self.id_card_entry = tk.Entry(self.form_frame, textvariable=self.condition_var, 
                                     width=35,
                                     font=('Microsoft YaHei', 9),
                                     relief='solid', bd=1)
        
        # 状态选择框
        self.status_combobox = ttk.Combobox(
            self.form_frame,
            textvariable=self.condition_var,
            state="readonly",
            width=33,
            font=('Microsoft YaHei', 9)
        )
        self.status_combobox["values"] = Repair.LEGAL_STATUSES
        
        # 初始显示状态选择框
        self.status_combobox.grid(row=row, column=1, columnspan=2, padx=5, pady=12)
        if Repair.LEGAL_STATUSES:
            self.status_combobox.current(0)
    
    def _add_form_buttons(self, row: int):
        """添加表单操作按钮"""
        btn_container = tk.Frame(self.form_frame, bg='#f0f2f5')
        btn_container.grid(row=row, column=1, columnspan=2, pady=20)
        
        # 确认按钮
        self.confirm_btn = tk.Button(btn_container, text="确认查询", 
                                    bg='#1890ff', fg='white',
                                    font=('Microsoft YaHei', 10, 'bold'),
                                    relief='raised', bd=2,
                                    cursor='hand2',
                                    command=self.on_confirm)
        self.confirm_btn.grid(row=0, column=0, padx=15)
        
        def on_confirm_enter(e):
            self.confirm_btn.config(bg='#40a9ff')
        
        def on_confirm_leave(e):
            self.confirm_btn.config(bg='#1890ff')
        
        self.confirm_btn.bind("<Enter>", on_confirm_enter)
        self.confirm_btn.bind("<Leave>", on_confirm_leave)
        
        # 取消按钮
        self.cancel_btn = tk.Button(btn_container, text="取消", 
                                   bg='white', fg='#595959',
                                   font=('Microsoft YaHei', 10),
                                   relief='raised', bd=1,
                                   command=self.destroy)
        self.cancel_btn.grid(row=0, column=1, padx=15)
        
        def on_cancel_enter(e):
            self.cancel_btn.config(bg='#f5f5f5')
        
        def on_cancel_leave(e):
            self.cancel_btn.config(bg='white')
        
        self.cancel_btn.bind("<Enter>", on_cancel_enter)
        self.cancel_btn.bind("<Leave>", on_cancel_leave)
    
    def _switch_query_condition(self, *args):
        """切换查询条件控件"""
        query_type = self.type_var.get()
        if query_type == "id_card":
            self.status_combobox.grid_forget()
            self.id_card_entry.grid(row=1, column=1, columnspan=2, padx=5, pady=12)
        else:
            self.id_card_entry.grid_forget()
            self.status_combobox.grid(row=1, column=1, columnspan=2, padx=5, pady=12)
    
    def set_confirm_callback(self, callback):
        self.confirm_callback = callback
    
    def on_confirm(self):
        query_type = self.type_var.get()
        query_condition = self.condition_var.get().strip()
        
        # 输入校验
        if not query_condition:
            self._show_modal_warning("查询条件不能为空")
            return
        
        if query_type == "id_card" and len(query_condition) != 18:
            self._show_modal_warning("居民身份证号需为18位")
            return
        
        if self.confirm_callback:
            try:
                self.confirm_callback(query_type, query_condition)
                self.destroy()
            except Exception as e:
                self._show_modal_error(f"查询出错：{str(e)}")
    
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
        error_window.title("查询失败")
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

class MyRepairsWindow(tk.Toplevel):
    """我的报修记录窗口"""
    
    def __init__(self, parent, repair_controller, resident_info: dict):
        super().__init__(parent)
        self.title(f"我的报修 - {resident_info.get('name', '居民')}")
        self.geometry("900x700")
        self.configure(bg='#f0f2f5')
        
        self.repair_controller = repair_controller
        self.resident_info = resident_info
        
        self._create_title_frame()
        self._create_content_widgets()
        self._load_repairs()
        
        self._center_window()
        self._bind_mouse_wheel()
        
        # 绑定窗口关闭事件
        self.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _create_title_frame(self):
        """创建标题区域"""
        title_frame = tk.Frame(self, bg='#2c3e50')
        title_frame.pack(fill='x', pady=(0, 12))
        
        # 左侧标题
        title_label = tk.Label(title_frame, text="🔧 我的报修", 
                              font=('Microsoft YaHei', 16, 'bold'),
                              bg='#2c3e50', fg='white')
        title_label.pack(side=tk.LEFT, padx=20, pady=12)
        
        # 右侧关闭按钮
        close_btn = tk.Button(title_frame, text="✕", 
                            bg="#c7c7c7", fg='white',
                            font=('Microsoft YaHei', 12, 'bold'),
                            relief='flat', bd=0,
                            cursor='hand2',
                            command=self._on_close)
        close_btn.pack(side=tk.RIGHT, padx=20, pady=12)
        
        def on_enter(e):
            close_btn.config(fg='#ff6b6b')
        def on_leave(e):
            close_btn.config(fg='white')
        
        close_btn.bind("<Enter>", on_enter)
        close_btn.bind("<Leave>", on_leave)
    
    def _create_content_widgets(self):
        """创建内容组件"""
        # 主容器
        main_frame = tk.Frame(self, bg='#f0f2f5')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 功能区域
        self._create_function_area(main_frame)
        
        # 报修列表表格
        self._create_repairs_table(main_frame)
        
        # 状态栏
        self.status_bar = tk.Label(main_frame, text="就绪",
                                  bg='#f0f2f5', fg='#595959',
                                  font=('Microsoft YaHei', 8),
                                  relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(fill=tk.X, pady=(8, 0))
        
        # 配置权重
        main_frame.columnconfigure(0, weight=1)
    
    def _create_function_area(self, parent):
        """创建功能按钮区域"""
        func_frame = tk.Frame(parent, bg='white', relief='raised', bd=1)
        func_frame.pack(fill=tk.X, pady=(0, 12))

        # 按钮容器
        btn_frame = tk.Frame(func_frame, bg='white')
        btn_frame.pack(fill=tk.X, padx=15, pady=15)
        
        # 定义按钮配置
        button_configs = [
            ("📝 查看详情", "#1890ff", self._view_repair_detail),
            ("➕ 新建报修", "#52c41a", self._create_new_repair),
            ("🔄 刷新列表", "#52c41a", self._load_repairs, ),
        ]
        
        for i, (text, color, command, tooltip_text) in enumerate(button_configs):
            btn = tk.Button(btn_frame, text=text,
                          bg='white', fg=color,
                          font=('Microsoft YaHei', 10, 'bold'),
                          relief='raised', bd=2,
                          cursor='hand2',
                          command=command,
                          height=1, width=12,
                          padx=10, pady=6)
            btn.grid(row=0, column=i, padx=(0, 10))
            
            # 悬停效果
            self._bind_hover_effect(btn, {'bg': color, 'fg': 'white'}, {'bg': 'white', 'fg': color})
            
            # 添加工具提示
            self._create_tooltip(btn, tooltip_text)
        
        # 配置列权重
        for i in range(len(button_configs)):
            btn_frame.columnconfigure(i, weight=1)
    
    def _create_repairs_table(self, parent):
        """创建报修列表表格"""
        # 表格标题栏
        table_header = tk.Frame(parent, bg='#f0f2f5')
        table_header.pack(fill=tk.X, pady=(0, 8))
        
        # 左侧标题
        title_label = tk.Label(table_header, text="📋 我的报修记录", 
                              font=('Microsoft YaHei', 12, 'bold'),
                              bg='#f0f2f5', fg='#262626')
        title_label.pack(side=tk.LEFT)
        
        # 右侧统计信息
        self.stats_label = tk.Label(table_header, text="加载中...",
                                   bg='#f0f2f5', fg='#595959',
                                   font=('Microsoft YaHei', 9))
        self.stats_label.pack(side=tk.RIGHT)
        
        # 表格容器
        self.table_frame = tk.Frame(parent, bg='white', relief='raised', bd=1)
        self.table_frame.pack(fill=tk.BOTH, expand=True)
        
        # 设置表格样式
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure("Treeview",
                       background='white',
                       foreground='#262626',
                       fieldbackground='white',
                       borderwidth=1,
                       relief='flat',
                       font=('Microsoft YaHei', 9),
                       rowheight=25)
        
        style.configure("Treeview.Heading",
                       background='#fafafa',
                       foreground='#262626',
                       font=('Microsoft YaHei', 10, 'bold'),
                       borderwidth=1,
                       relief='flat')
        
        style.map("Treeview",
                 background=[('selected', '#177590')])
        
        # 创建表格
        self.repairs_table = ttk.Treeview(
            self.table_frame,
            columns=('repair_no', 'content', 'status', 'create_time', 'handler'),
            show='headings',
            style="Treeview",
            height=15
        )
        
        # 配置列
        columns_config = [
            ('repair_no', '报修单号', 150, tk.CENTER),
            ('content', '报修内容', 250, tk.CENTER),
            ('status', '状态', 120, tk.CENTER),
            ('create_time', '提交时间', 180, tk.CENTER),
            ('handler', '处理人', 120, tk.CENTER)
        ]
        
        for col, text, width, anchor in columns_config:
            self.repairs_table.heading(col, text=text, anchor=anchor)
            self.repairs_table.column(col, width=width, anchor=anchor, minwidth=width//2)
        
        # 添加滚动条
        self._add_scrollbars()
    
    def _add_scrollbars(self):
        """添加滚动条"""
        # 垂直滚动条
        v_scroll = ttk.Scrollbar(self.table_frame, orient='vertical',
                                command=self.repairs_table.yview)
        self.repairs_table.configure(yscrollcommand=v_scroll.set)
        
        # 水平滚动条
        h_scroll = ttk.Scrollbar(self.table_frame, orient='horizontal',
                                command=self.repairs_table.xview)
        self.repairs_table.configure(xscrollcommand=h_scroll.set)
        
        # 布局
        self.repairs_table.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew', columnspan=2)
        
        # 配置权重
        self.table_frame.grid_rowconfigure(0, weight=1)
        self.table_frame.grid_columnconfigure(0, weight=1)
    
    def _bind_mouse_wheel(self):
        """绑定鼠标滚轮事件"""
        self.repairs_table.bind("<MouseWheel>", self._on_mouse_wheel)
        self.repairs_table.bind("<Button-4>", self._on_mouse_wheel)
        self.repairs_table.bind("<Button-5>", self._on_mouse_wheel)
        
        self.bind("<MouseWheel>", self._on_window_mouse_wheel)
        self.bind("<Button-4>", self._on_window_mouse_wheel)
        self.bind("<Button-5>", self._on_window_mouse_wheel)
    
    def _on_mouse_wheel(self, event):
        """处理鼠标滚轮事件"""
        if event.widget == self.repairs_table:
            if event.delta:
                self.repairs_table.yview_scroll(int(-1 * (event.delta / 120)), "units")
            else:
                if event.num == 4:
                    self.repairs_table.yview_scroll(-1, "units")
                elif event.num == 5:
                    self.repairs_table.yview_scroll(1, "units")
        return "break"
    
    def _on_window_mouse_wheel(self, event):
        """处理窗口鼠标滚轮事件"""
        x, y = self.repairs_table.winfo_rootx(), self.repairs_table.winfo_rooty()
        width, height = self.repairs_table.winfo_width(), self.repairs_table.winfo_height()
        
        if x <= event.x_root <= x + width and y <= event.y_root <= y + height:
            if event.delta:
                self.repairs_table.yview_scroll(int(-1 * (event.delta / 120)), "units")
            else:
                if event.num == 4:
                    self.repairs_table.yview_scroll(-1, "units")
                elif event.num == 5:
                    self.repairs_table.yview_scroll(1, "units")
    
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
    
    def _create_tooltip(self, widget, text):
        """创建工具提示"""
        tooltip = None
        
        def show_tooltip(event):
            nonlocal tooltip
            x, y, _, _ = widget.bbox("insert")
            x += widget.winfo_rootx() + 25
            y += widget.winfo_rooty() + 25
            
            tooltip = tk.Toplevel(widget)
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{x}+{y}")
            
            label = tk.Label(tooltip, text=text, 
                           justify='left',
                           background="#ffffe0", 
                           relief='solid', 
                           borderwidth=1,
                           font=("Microsoft YaHei", 8))
            label.pack()
            
            tooltip.after(3000, hide_tooltip)
        
        def hide_tooltip():
            nonlocal tooltip
            if tooltip:
                tooltip.destroy()
                tooltip = None
        
        widget.bind("<Enter>", show_tooltip)
        widget.bind("<Leave>", lambda e: hide_tooltip())
    
    def _load_repairs(self):
        """加载用户的报修记录"""
        try:
            self.status_bar.config(text="正在加载报修数据...")
            self.update()
            
            # 获取用户的报修记录
            repairs = self._get_user_repairs()
            
            # 清空现有数据
            for item in self.repairs_table.get_children():
                self.repairs_table.delete(item)
            
            # 统计各种状态的报修数量
            status_counts = {'待处理': 0, '处理中': 0, '已完成': 0, '已关闭': 0}
            
            # 插入新数据
            for repair in repairs:
                item_id = self.repairs_table.insert(
                    "", tk.END,
                    values=(
                        repair["repair_no"],
                        repair["content"],
                        repair["status"],
                        repair["create_time"],
                        repair.get("handler", "待分配")
                    )
                )
                
                # 统计状态
                status = repair.get("status", "")
                if status in status_counts:
                    status_counts[status] += 1
                
                # 根据状态设置行颜色
                status = repair.get("status", "")
                if status == '待处理':
                    self.repairs_table.tag_configure('待处理', background="#ffe7e7")
                    self.repairs_table.item(item_id, tags=('待处理',))
                elif status == '处理中':
                    self.repairs_table.tag_configure('处理中', background="#eeffdc")
                    self.repairs_table.item(item_id, tags=('处理中',))
                elif status == '已完成':
                    self.repairs_table.tag_configure('已完成', background='#e6f7ff')
                    self.repairs_table.item(item_id, tags=('已完成',))
                elif status == '已关闭':
                    self.repairs_table.tag_configure('已关闭', background="#f5f5f5")
                    self.repairs_table.item(item_id, tags=('已关闭',))
            
            # 更新统计信息
            total = len(repairs)
            stats_text = f"总计: {total} | 待处理: {status_counts['待处理']} | 处理中: {status_counts['处理中']} | 已完成: {status_counts['已完成']}"
            self.stats_label.config(text=stats_text)
            
            # 更新状态栏
            if total > 0:
                self.status_bar.config(text=f"成功加载 {total} 条报修记录")
            else:
                self.status_bar.config(text="您还没有提交过报修")
            
        except Exception as e:
            self.status_bar.config(text=f"加载失败: {str(e)}")
            self._show_error_dialog("加载失败", f"加载报修数据失败: {str(e)}")
    
    def _get_user_repairs(self):
        """获取用户的报修记录"""
        # 方法1：通过控制器获取
        if hasattr(self.repair_controller, 'get_user_repairs'):
            return self.repair_controller.get_user_repairs(self.resident_info.get('id_card', ''))
        
        # 方法2：通过模型获取
        elif hasattr(self.repair_controller, 'model') and hasattr(self.repair_controller.model, 'get_user_repairs'):
            return self.repair_controller.model.get_user_repairs(self.resident_info.get('id_card', ''))
        
    def _view_repair_detail(self):
        """查看报修详情"""
        selected_items = self.repairs_table.selection()
        if not selected_items:
            self._show_warning_dialog("操作提示", "请先选择要查看的报修记录")
            return
        
        # 获取选中报修的编号
        selected_repair_no = self.repairs_table.item(selected_items[0])["values"][0]
        
        # 调用控制器查看详情
        if hasattr(self.repair_controller, 'view_repair_details'):
            self.repair_controller.view_repair_details(selected_repair_no)
        else:
            self._show_repair_detail_window(selected_repair_no)
    
    def _show_repair_detail_window(self, repair_no: str):
        """显示报修详情窗口"""
        detail_window = tk.Toplevel(self)
        detail_window.title(f"报修详情 - {repair_no}")
        detail_window.geometry("700x500")
        detail_window.configure(bg='#f0f2f5')
        detail_window.transient(self)
        detail_window.grab_set()
        
        # 标题
        title_frame = tk.Frame(detail_window, bg='#1890ff')
        title_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(title_frame, text=f"📝 报修详情 - {repair_no}", 
                font=('Microsoft YaHei', 14, 'bold'),
                bg='#1890ff', fg='white').pack(pady=12)
        
        # 主要容器
        main_frame = tk.Frame(detail_window, bg='#f0f2f5', padx=20, pady=10)
        main_frame.pack(fill='both', expand=True)
        
        # 获取报修详情（模拟）
        repair_detail = self._get_repair_detail(repair_no)
        
        # 创建详情界面
        self._create_detail_view(main_frame, repair_detail)
        
        # 关闭按钮
        close_frame = tk.Frame(main_frame, bg='#f0f2f5')
        close_frame.pack(pady=20)
        
        tk.Button(close_frame, text="关闭", 
                 bg='#1890ff', fg='white',
                 font=('Microsoft YaHei', 10),
                 command=detail_window.destroy,
                 padx=30, pady=8).pack()
    
    def _get_repair_detail(self, repair_no: str):
        """获取报修详情（模拟）"""
        return {
            'repair_no': repair_no,
            'title': '卫生间水管漏水',
            'content': '卫生间水槽下方水管漏水严重，需要紧急维修',
            'status': '处理中',
            'status_history': [
                {'time': '2023-12-15 10:30', 'action': '提交报修'},
                {'time': '2023-12-15 11:00', 'action': '已受理', 'handler': '张三'},
                {'time': '2023-12-15 15:00', 'action': '已安排维修'},
                {'time': '2023-12-16 09:00', 'action': '开始处理', 'handler': '李师傅'}
            ],
            'contact_info': {
                'name': self.resident_info.get('name', ''),
                'phone': '13800138000',
                'address': self.resident_info.get('address', '')
            },
            'create_time': '2023-12-15 10:30:00',
            'handler': '张三',
            'notes': '请保持电话畅通，维修人员会提前联系'
        }
    
    def _create_detail_view(self, parent, repair_detail: dict):
        """创建详情视图"""
        # 详细信息卡片
        card = tk.Frame(parent, bg='white', relief='raised', bd=1)
        card.pack(fill='x', pady=(0, 15))
        
        # 标题
        tk.Label(card, text="📋 报修信息", 
                font=('Microsoft YaHei', 12, 'bold'),
                bg='white', fg='#262626').pack(anchor='w', padx=15, pady=(12, 10))
        
        # 详情内容
        content_frame = tk.Frame(card, bg='white')
        content_frame.pack(fill='x', padx=15, pady=(0, 15))
        
        # 基本信息
        info_fields = [
            ('报修单号:', repair_detail.get('repair_no', '')),
            ('报修内容:', repair_detail.get('content', '')),
            ('当前状态:', repair_detail.get('status', '')),
            ('提交时间:', repair_detail.get('create_time', '')),
            ('处理人:', repair_detail.get('handler', '待分配')),
            ('联系电话:', repair_detail.get('contact_info', {}).get('phone', '')),
            ('联系地址:', repair_detail.get('contact_info', {}).get('address', ''))
        ]
        
        for i, (label, value) in enumerate(info_fields):
            row = i
            
            # 标签
            tk.Label(content_frame, text=label,
                    font=('Microsoft YaHei', 9),
                    bg='white', fg='#666666').grid(row=row, column=0, 
                                                  sticky='w', padx=(0, 10), pady=8)
            
            # 值
            tk.Label(content_frame, text=value,
                    font=('Microsoft YaHei', 9),
                    bg='white', fg='#262626').grid(row=row, column=1, 
                                                  sticky='w', pady=8)
    
    def _create_new_repair(self):
        """创建新的报修"""
        if hasattr(self.repair_controller, 'create_new_repair'):
            self.repair_controller.create_new_repair(self.resident_info)
        else:
            self._show_create_repair_window()
    
    def _show_create_repair_window(self):
        """显示创建报修窗口"""
        create_window = tk.Toplevel(self)
        create_window.title("新建报修")
        create_window.geometry("500x400")
        create_window.configure(bg='#f0f2f5')
        create_window.transient(self)
        create_window.grab_set()
        
        # 标题
        title_frame = tk.Frame(create_window, bg='#2c3e50')
        title_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(title_frame, text="➕ 新建报修", 
                font=('Microsoft YaHei', 14, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=12)
        
        # 表单容器
        form_frame = tk.Frame(create_window, bg='#f0f2f5', padx=20, pady=10)
        form_frame.pack(fill='both', expand=True)
        
        # 报修内容
        tk.Label(form_frame, text="报修内容:", 
                font=('Microsoft YaHei', 10),
                bg='#f0f2f5', fg='#262626').pack(anchor='w', pady=(0, 5))
        
        content_text = tk.Text(form_frame, height=8, width=50,
                             font=('Microsoft YaHei', 9),
                             relief='solid', bd=1, wrap='word')
        content_text.pack(pady=(0, 15))
        
        # 字数统计
        word_count_label = tk.Label(form_frame, text="0/200",
                                   bg='#f0f2f5', fg='#666666',
                                   font=('Microsoft YaHei', 8))
        word_count_label.pack(anchor='e')
        
        def update_word_count(event=None):
            content = content_text.get("1.0", "end-1c")
            word_count = len(content)
            word_count_label.config(text=f"{word_count}/200")
            if word_count > 200:
                word_count_label.config(fg='red')
            else:
                word_count_label.config(fg='#666666')
        
        content_text.bind("<KeyRelease>", update_word_count)
        
        # 按钮区域
        button_frame = tk.Frame(form_frame, bg='#f0f2f5')
        button_frame.pack(pady=20)
        
        def submit_repair():
            content = content_text.get("1.0", "end-1c").strip()
            if not content:
                messagebox.showwarning("输入错误", "请填写报修内容")
                return
            
            if len(content) > 200:
                messagebox.showwarning("输入错误", "报修内容不能超过200字")
                return
            
            # 模拟提交
            messagebox.showinfo("提交成功", "报修已提交，我们会尽快处理")
            create_window.destroy()
            self._load_repairs()  # 刷新列表
        
        tk.Button(button_frame, text="提交报修", 
                 bg='#1890ff', fg='white',
                 font=('Microsoft YaHei', 10, 'bold'),
                 command=submit_repair,
                 padx=20, pady=8).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="取消", 
                 bg='white', fg='#595959',
                 font=('Microsoft YaHei', 10),
                 command=create_window.destroy,
                 padx=20, pady=8).pack(side=tk.LEFT, padx=10)
    
    
    def _show_warning_dialog(self, title, message):
        """显示警告对话框"""
        messagebox.showwarning(title, message)
    
    def _show_error_dialog(self, title, message):
        """显示错误对话框"""
        messagebox.showerror(title, message)
    
    def _center_window(self):
        """窗口居中显示"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'+{x}+{y}')
    
    def _on_close(self):
        """窗口关闭处理"""
        self.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    root.title("报修管理界面测试")
    root.geometry("1000x600")
    repair_view = RepairMainView(root)
    
    # 模拟测试数据
    test_data = [
        {
            "repair_no": "REP20231215000001",
            "name": "张三",
            "id_card": "110101199001011234",
            "content": "卫生间漏水",
            "status": "已提交",
            "create_time": "2023-12-15 09:30:00"
        },
        {
            "repair_no": "REP20231215000002",
            "name": "李四",
            "id_card": "110101198505055678",
            "content": "电路故障，客厅灯不亮",
            "status": "处理中",
            "create_time": "2023-12-15 10:15:00"
        },
        {
            "repair_no": "REP20231214000003",
            "name": "王五",
            "id_card": "110101197812123456",
            "content": "厨房水龙头损坏需要更换",
            "status": "已完成",
            "create_time": "2023-12-14 14:20:00"
        }
    ]
    
    repair_view.update_table(test_data)
    root.mainloop()
    