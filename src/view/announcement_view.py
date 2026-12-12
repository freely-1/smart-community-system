# src/view/announcement_view.py
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from tkinter import Text, StringVar
from typing import Optional, Callable, List, Dict

class AnnouncementMainView(tk.Frame):
    """公告管理主视图 (MVC 模式中的视图层)"""
    
    def __init__(self, parent: tk.Tk):
        super().__init__(parent)
        self.parent = parent
        self.configure(bg='#f0f2f5')
        self.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # 窗口引用管理
        self.query_form = None
        
        # 1. 工具栏 (发布、查询、删除按钮)
        self._create_toolbar()
        
        # 2. 公告列表表格 (核心展示区域，支持滚动)
        self._create_table()
        
        # 控制器绑定 (MVC 分层: 视图不处理业务逻辑，通过控制器交互)
        self.controller = None
    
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
        
        # ① 发布公告按钮
        self.add_btn = tk.Button(left_frame, text="📢 发布公告", 
                                **button_style,
                                command=self._open_add_form)
        self.add_btn.pack(side=tk.LEFT, padx=3)
        self._bind_hover_effect(self.add_btn, hover_style, button_style)
        
        # ② 查询公告按钮
        self.query_btn = tk.Button(left_frame, text="🔍 查询公告", 
                                  **button_style,
                                  command=self._open_query_form)
        self.query_btn.pack(side=tk.LEFT, padx=3)
        self._bind_hover_effect(self.query_btn, hover_style, button_style)
        
        # ③ 删除公告按钮
        self.delete_btn = tk.Button(left_frame, text="🗑️ 删除公告", 
                                   **button_style,
                                   command=self._delete_click)
        self.delete_btn.pack(side=tk.LEFT, padx=3)
        self._bind_hover_effect(self.delete_btn, hover_style, button_style)
        
        # 右侧刷新按钮
        right_frame = tk.Frame(self.toolbar, bg='white')
        right_frame.pack(side=tk.RIGHT, padx=15, pady=8)
        
        # 刷新按钮
        self.refresh_btn = tk.Button(right_frame, text="🔄 刷新", 
                                    bg='white', fg='#52c41a',
                                    font=('Microsoft YaHei', 9, 'bold'),
                                    relief='raised', bd=1,
                                    cursor='hand2',
                                    command=self._refresh_all_announcements)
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
        """创建公告列表表格"""
        # 表格标题
        table_title = tk.Label(self, text="公告列表", 
                              font=('Microsoft YaHei', 12, 'bold'),
                              bg='#f0f2f5',
                              fg='#262626')
        table_title.pack(anchor='w', pady=(0, 8))
        
        # 表格容器
        self.table_frame = tk.Frame(self, bg='white', relief='raised', bd=1)
        self.table_frame.pack(fill=tk.BOTH, expand=True, side=tk.TOP, pady=(0, 12))
        
        # 滚动条 (垂直+水平，适配大量数据)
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
        
        # 表格
        self.ann_table = ttk.Treeview(
            self.table_frame,
            columns=('ann_no', 'title', 'push_scope', 'publish_time'),
            show='headings',
            yscrollcommand=self.v_scroll.set,
            xscrollcommand=self.h_scroll.set,
            style="Treeview"
        )
        
        # 配置滚动条
        self.v_scroll.config(command=self.ann_table.yview)
        self.h_scroll.config(command=self.ann_table.xview)
        
        # 使用grid布局
        self.ann_table.grid(row=0, column=0, sticky='nsew')
        self.v_scroll.grid(row=0, column=1, sticky='ns')
        self.h_scroll.grid(row=1, column=0, sticky='ew', columnspan=2)
        
        # 配置grid权重
        self.table_frame.grid_rowconfigure(0, weight=1)
        self.table_frame.grid_columnconfigure(0, weight=1)
        
        # 配置表格列
        self._config_table_columns()
        
        # 状态栏
        self.status_bar = tk.Label(self, text="就绪", 
                                  bg='#f0f2f5', fg='#595959',
                                  font=('Microsoft YaHei', 8),
                                  relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(fill=tk.X, pady=(5, 0))
    
    def _config_table_columns(self):
        """配置表格列 (确保界面美观，内容不截断)"""
        column_config = [
            ('ann_no', "公告编号", 180, tk.CENTER),
            ('title', "公告标题", 280, tk.CENTER),
            ('push_scope', "推送范围", 120, tk.CENTER),
            ('publish_time', "发布时间", 160, tk.CENTER)
        ]
        
        for col_id, heading, width, anchor in column_config:
            self.ann_table.heading(col_id, text=heading, anchor=anchor)
            self.ann_table.column(col_id, width=width, minwidth=width//2, anchor=anchor)
    
    def update_table(self, ann_data: List[Dict]):
        """更新表格数据"""
        # 保存当前选择
        selected_items = self.ann_table.selection()
        selected_id = None
        if selected_items:
            selected_id = self.ann_table.item(selected_items[0])['values'][0]
        
        # 清空现有数据
        for item in self.ann_table.get_children():
            self.ann_table.delete(item)
        
        # 插入新数据 (转换推送范围为中文，提升可读性)
        for ann in ann_data:
            scope_text = "全体居民" if ann["push_scope"] == "0" else "定向居民"
            item_id = self.ann_table.insert('', 'end', values=(
                ann["ann_no"],
                ann["title"],
                scope_text,
                ann["publish_time"]
            ))
            
            # 根据推送范围设置行颜色
            if ann["push_scope"] == "0":  # 全体居民
                self.ann_table.tag_configure('全体', background="#e6f7ff")
                self.ann_table.item(item_id, tags=('全体',))
            else:  # 定向居民
                self.ann_table.tag_configure('定向', background="#eeffdc")
                self.ann_table.item(item_id, tags=('定向',))
            
            # 恢复之前的选择
            if selected_id and ann["ann_no"] == selected_id:
                self.ann_table.selection_set(item_id)
                self.ann_table.see(item_id)
        
        # 更新状态栏
        self.status_bar.config(text=f"共 {len(ann_data)} 个公告")
    
    def set_controller(self, controller):
        """绑定控制器 (由外部调用，建立视图与控制器的关联)"""
        self.controller = controller
    
    def _open_add_form(self):
        """打开发布公告表单"""
        if self.controller:
            add_form = AddAnnouncementForm(self.parent)
            # 绑定表单确认回调
            add_form.set_confirm_callback(self.controller.handle_add_announcement)
    
    def _open_query_form(self):
        """打开查询公告表单"""
        if self.controller:
            # 如果已有查询表单，先关闭
            if self.query_form and self.query_form.winfo_exists():
                self.query_form.destroy()
            
            # 创建新表单
            self.query_form = QueryAnnouncementForm(self.parent)
            self.query_form.set_confirm_callback(self.controller.handle_query_announcement)
            
            # 绑定关闭事件
            self.query_form.protocol("WM_DELETE_WINDOW", self._on_query_form_close)
    
    def _on_query_form_close(self):
        """查询表单关闭时的处理"""
        if self.query_form:
            self.query_form.destroy()
            self.query_form = None
    
    def _delete_click(self):
        """删除按钮点击事件"""
        selected_items = self.ann_table.selection()
        if not selected_items:
            messagebox.showwarning("操作提示", "请先在表格中选中要删除的公告")  
            return  
        
        # 确认删除
        if messagebox.askyesno("确认删除", "确定要删除选中的公告吗？"):
            if self.controller:
                self.controller.handle_delete_announcement()
    
    def set_resident_permissions(self):
        """设置居民权限 - 居民只能查看公告，不能发布公告"""
        if hasattr(self, 'add_btn'):
            self.add_btn.config(state='disabled')
            self.add_btn.config(
                bg='#cccccc',  # 灰色背景表示禁用
                fg='#666666',
                cursor='arrow'  # 普通光标，不是手形
            )

    def _refresh_all_announcements(self):
        """手动刷新公告数据"""
        if self.controller:
            self.refresh_btn.config(state=tk.DISABLED)
            if hasattr(self.controller, '_refresh_all_announcements'):
                self.controller._refresh_all_announcements()
            self.status_bar.config(text="刷新完成")
            self.after(1000, lambda: self.refresh_btn.config(state=tk.NORMAL))
    
    def cleanup(self):
        """清理资源"""
        # 关闭查询表单
        if self.query_form and self.query_form.winfo_exists():
            self.query_form.destroy()
            self.query_form = None


# 发布公告表单 (子窗口)
class AddAnnouncementForm(tk.Toplevel):
    """发布公告表单 (包含标题、内容、推送范围等字段)"""
    
    def __init__(self, parent: tk.Tk):
        super().__init__(parent)
        self.title("发布社区公告")
        self.geometry("720x650")
        self.configure(bg='#f0f2f5')
        self.transient(parent)
        self.grab_set()
        self.resizable(False, False)
        
        # 标题区域
        title_frame = tk.Frame(self, bg='#2c3e50')
        title_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(title_frame, text="📢 发布新公告", 
                font=('Microsoft YaHei', 16, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=12)
        
        # 表单容器
        self.form_container = tk.Frame(self, bg='#f0f2f5')
        self.form_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # 1. 公告标题 (必填，带*标识)
        self._add_form_field("title", "公告标题*（≤50字）:", 0, 45)
        
        # 2. 推送范围 (单选按钮)
        self._add_scope_radio(row=1)
        
        # 3. 定向居民ID (仅推送范围为"定向"时显示，必填)
        self._add_targeted_id_field(row=2)
        
        # 4. 公告内容 (必填，多行输入，带*标识)
        self._add_content_text(row=3)
        
        # 5. 操作按钮 (确认/取消)
        self._add_form_buttons(row=4)
        
        # 回调函数
        self.confirm_callback: Optional[Callable] = None
        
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
    
    def _add_form_field(self, var_name: str, label_text: str, row: int, entry_width: int = 30):
        """添加表单字段通用方法"""
        # 标签
        label = tk.Label(self.form_container, text=label_text,
                        bg='#f0f2f5', fg='#262626',
                        font=('Microsoft YaHei', 10))
        label.grid(row=row, column=0, sticky=tk.W, padx=5, pady=8)
        
        # 输入框
        var = StringVar()
        entry = tk.Entry(self.form_container, textvariable=var, width=entry_width,
                        font=('Microsoft YaHei', 9),
                        relief='solid', bd=1)
        entry.grid(row=row, column=1, columnspan=2, padx=5, pady=8)
        
        # 将变量绑定到实例，便于后续获取值
        setattr(self, var_name, var)
        return entry
    
    def _add_scope_radio(self, row: int):
        """添加推送范围单选按钮"""
        # 标签
        label = tk.Label(self.form_container, text="推送范围:", 
                        bg='#f0f2f5', fg='#262626',
                        font=('Microsoft YaHei', 10))
        label.grid(row=row, column=0, sticky=tk.W, padx=5, pady=8)
        
        # 框架
        scope_frame = tk.Frame(self.form_container, bg='#f0f2f5')
        scope_frame.grid(row=row, column=1, columnspan=2, sticky=tk.W, padx=5, pady=8)
        
        # 全体居民单选
        self.scope_var = tk.IntVar(value=0)
        all_radio = tk.Radiobutton(
            scope_frame,
            text="全体居民",
            variable=self.scope_var,
            value=0,
            command=self._toggle_targeted_field,
            bg='#f0f2f5', fg='#262626',
            font=('Microsoft YaHei', 9),
            selectcolor='#f0f2f5'
        )
        all_radio.pack(side=tk.LEFT, padx=(0, 20))
        
        # 定向居民单选
        targeted_radio = tk.Radiobutton(
            scope_frame,
            text="定向居民",
            variable=self.scope_var,
            value=1,
            command=self._toggle_targeted_field,
            bg='#f0f2f5', fg='#262626',
            font=('Microsoft YaHei', 9),
            selectcolor='#f0f2f5'
        )
        targeted_radio.pack(side=tk.LEFT)
    
    def _add_targeted_id_field(self, row: int):
        """添加定向居民 ID 输入字段 (默认隐藏)"""
        self.targeted_label = tk.Label(self.form_container, 
                                      text="定向居民ID* (逗号分隔):",
                                      bg='#f0f2f5', fg='#262626',
                                      font=('Microsoft YaHei', 10))
        
        # 输入框
        self.targeted_var = StringVar()
        self.targeted_entry = tk.Entry(
            self.form_container,
            textvariable=self.targeted_var,
            width=45,
            font=('Microsoft YaHei', 9),
            relief='solid', bd=1
        )
        
        # 提示信息
        self.targeted_hint = tk.Label(
            self.form_container,
            text="例: 110101199001011234,310101198505055678 (多个ID用逗号分隔)",
            bg='#f0f2f5', fg='#666666',
            font=('Microsoft YaHei', 8)
        )
    
    def _add_content_text(self, row: int):
        """添加公告内容多行输入框"""
        # 标签
        label = tk.Label(self.form_container, text="公告内容*（≤500字）:", 
                        bg='#f0f2f5', fg='#262626',
                        font=('Microsoft YaHei', 10))
        label.grid(row=row, column=0, sticky=tk.NW, padx=5, pady=8)
        
        # 多行文本框
        self.content_text = Text(self.form_container, width=45, height=8, wrap=tk.WORD,
                                font=('Microsoft YaHei', 9),
                                relief='solid', bd=1)
        self.content_text.grid(row=row, column=1, columnspan=2, padx=5, pady=8)
        
        # 字数统计标签
        self.word_count_label = tk.Label(
            self.form_container,
            text="当前字数: 0/500",
            bg='#f0f2f5', fg='#666666',
            font=('Microsoft YaHei', 8)
        )
        self.word_count_label.grid(row=row+1, column=1, sticky=tk.E, padx=5)
        
        # 绑定文本变化事件
        self.content_text.bind("<KeyRelease>", self._update_word_count)
    
    def _add_form_buttons(self, row: int):
        """添加表单操作按钮 (确认/取消)"""
        btn_container = tk.Frame(self.form_container, bg='#f0f2f5')
        btn_container.grid(row=row, column=1, columnspan=2, pady=20)
        
        # 确认按钮
        self.confirm_btn = tk.Button(btn_container, text="确认发布", 
                                    bg='#1890ff', fg='white',
                                    font=('Microsoft YaHei', 10, 'bold'),
                                    relief='raised', bd=2,
                                    cursor='hand2',
                                    command=self._confirm_add)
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
    
    def _toggle_targeted_field(self):
        """切换推送范围时，显示/隐藏定向居民ID输入字段"""
        if self.scope_var.get() == 1:
            # 定向推送: 显示字段
            self.targeted_label.grid(row=2, column=0, sticky=tk.W, padx=5, pady=8)
            self.targeted_entry.grid(row=2, column=1, columnspan=2, sticky=tk.W+tk.E, padx=5, pady=8)
            self.targeted_hint.grid(row=3, column=1, columnspan=2, sticky=tk.W, padx=5)
        else:
            # 全体推送: 隐藏字段
            self.targeted_label.grid_forget()
            self.targeted_entry.grid_forget()
            self.targeted_hint.grid_forget()
    
    def _update_word_count(self, event: tk.Event):
        """实时更新公告内容字数统计"""
        content = self.content_text.get("1.0", tk.END).strip()
        word_count = len(content)
        self.word_count_label.config(text=f"当前字数: {word_count}/500")
        
        # 字数超限时提示
        if word_count > 500:
            self.word_count_label.config(fg='#e74c3c')
        else:
            self.word_count_label.config(fg='#666666')
    
    def _confirm_add(self):
        """确认发布公告"""
        # 1. 收集表单数据
        title = self.title.get().strip()
        scope = self.scope_var.get()
        content = self.content_text.get("1.0", tk.END).strip()
        
        # 处理定向ID
        targeted_ids = []
        if scope == 1:
            targeted_ids = [id_card.strip() for id_card in self.targeted_var.get().split(",") if id_card.strip()]
        
        # 2. 输入校验
        if not title:
            self._show_modal_warning("公告标题不能为空")
            return
        
        if len(title) > 50:
            self._show_modal_warning("公告标题长度不能超过50字")
            return
        
        if not content:
            self._show_modal_warning("公告内容不能为空")
            return
        
        if len(content) > 500:
            self._show_modal_warning("公告内容长度不能超过500字")
            return
        
        if scope == 1 and not targeted_ids:
            self._show_modal_warning("选择'定向居民'推送时，需指定至少1个居民身份证号")
            return
        
        if scope == 1:
            for id_card in targeted_ids:
                if len(id_card) != 18:
                    self._show_modal_warning(f"身份证号 [{id_card}] 不是18位")
                    return
        
        # 3. 传递数据给回调
        if self.confirm_callback:
            try:
                self.confirm_callback(title, content, scope, targeted_ids)
                self.destroy()
            except Exception as e:
                self._show_modal_error(f"公告发布出错：{str(e)}")
    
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
        error_window.title("发布失败")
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
    
    def set_confirm_callback(self, callback: Callable):
        """设置确认回调函数"""
        self.confirm_callback = callback


# 查询公告表单
class QueryAnnouncementForm(tk.Toplevel):
    """查询公告表单 (支持按推送范围查询)"""
    
    def __init__(self, parent: tk.Tk):
        super().__init__(parent)
        self.title("查询社区公告")
        self.geometry("520x320")
        self.configure(bg='#f0f2f5')
        self.transient(parent)
        self.grab_set()
        self.resizable(False, False)
        
        # 标题区域
        title_frame = tk.Frame(self, bg='#2c3e50')
        title_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(title_frame, text="🔍 查询公告", 
                font=('Microsoft YaHei', 16, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=12)
        
        # 表单容器
        self.form_container = tk.Frame(self, bg='#f0f2f5')
        self.form_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # 1. 查询类型 (单选)
        self._add_query_type_radio(row=0)
        
        # 2. 居民ID输入 (仅查询定向公告时显示)
        self._add_id_input_field(row=1)
        
        # 3. 操作按钮
        self._add_query_buttons(row=2)
        
        # 回调函数
        self.confirm_callback: Optional[Callable] = None
        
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
    
    def _add_query_type_radio(self, row: int):
        """添加查询类型单选按钮"""
        label = tk.Label(self.form_container, text="查询类型:", 
                        bg='#f0f2f5', fg='#262626',
                        font=('Microsoft YaHei', 10))
        label.grid(row=row, column=0, sticky=tk.W, padx=5, pady=15)
        
        # 框架
        radio_frame = tk.Frame(self.form_container, bg='#f0f2f5')
        radio_frame.grid(row=row, column=1, columnspan=2, sticky=tk.W, padx=5, pady=15)
        
        # 单选变量
        self.query_type_var = tk.IntVar(value=0)
        
        # 全体公告单选
        all_radio = tk.Radiobutton(
            radio_frame,
            text="全体公告",
            variable=self.query_type_var,
            value=0,
            command=self._toggle_id_input,
            bg='#f0f2f5', fg='#262626',
            font=('Microsoft YaHei', 9),
            selectcolor='#f0f2f5'
        )
        all_radio.pack(side=tk.LEFT, padx=(0, 20))
        
        # 定向我的公告单选
        targeted_radio = tk.Radiobutton(
            radio_frame,
            text="定向给我的公告",
            variable=self.query_type_var,
            value=1,
            command=self._toggle_id_input,
            bg='#f0f2f5', fg='#262626',
            font=('Microsoft YaHei', 9),
            selectcolor='#f0f2f5'
        )
        targeted_radio.pack(side=tk.LEFT)
    
    def _add_id_input_field(self, row: int):
        """添加居民ID输入字段 (默认隐藏)"""
        self.id_label = tk.Label(self.form_container, text="您的身份证号*:", 
                                bg='#f0f2f5', fg='#262626',
                                font=('Microsoft YaHei', 10))
        self.id_var = StringVar()
        self.id_entry = tk.Entry(self.form_container, textvariable=self.id_var, width=35,
                                font=('Microsoft YaHei', 9),
                                relief='solid', bd=1)
        self.id_hint = tk.Label(
            self.form_container,
            text="提示: 需输入您在系统中登记的18位身份证号",
            bg='#f0f2f5', fg='#666666',
            font=('Microsoft YaHei', 8)
        )
    
    def _add_query_buttons(self, row: int):
        """添加查询操作按钮"""
        btn_container = tk.Frame(self.form_container, bg='#f0f2f5')
        btn_container.grid(row=row, column=1, pady=20)
        
        # 确认按钮
        self.confirm_btn = tk.Button(btn_container, text="开始查询", 
                                    bg='#1890ff', fg='white',
                                    font=('Microsoft YaHei', 10, 'bold'),
                                    relief='raised', bd=2,
                                    cursor='hand2',
                                    command=self._confirm_query)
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
    
    def _toggle_id_input(self):
        """根据查询类型，切换居民ID输入字段显示/隐藏"""
        if self.query_type_var.get() == 1:
            self.id_label.grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
            self.id_entry.grid(row=1, column=1, columnspan=2, padx=5, pady=5)
            self.id_hint.grid(row=2, column=1, columnspan=2, sticky=tk.W, padx=5)
        else:
            self.id_label.grid_forget()
            self.id_entry.grid_forget()
            self.id_hint.grid_forget()
    
    def _confirm_query(self):
        """确认查询"""
        query_type = self.query_type_var.get()
        id_card = self.id_var.get().strip() if query_type == 1 else None
        
        # 校验
        if query_type == 1:
            if not id_card:
                messagebox.showwarning("输入错误", "查询定向给您的公告时，需输入身份证号")
                return
            if len(id_card) != 18:
                messagebox.showwarning("输入错误", "身份证号需为18位，请检查后重新输入")
                return
        
        # 传递查询条件给控制器
        if self.confirm_callback:
            self.confirm_callback(query_type, id_card)
            self.destroy()
    
    def set_confirm_callback(self, callback: Callable):
        self.confirm_callback = callback


# 测试: 单独运行视图 (验证界面显示是否正常)
if __name__ == "__main__":
    root = tk.Tk()
    root.title("公告管理视图测试")
    root.geometry("1000x600")
    
    # 创建主视图
    main_view = AnnouncementMainView(root)
    main_view.pack(fill=tk.BOTH, expand=True)
    
    # 模拟更新表格数据
    test_data = [
        {
            "ann_no": "ANN20240701000001",
            "title": "社区夏季健康讲座通知",
            "push_scope": "0",
            "publish_time": "2024-07-01 10:00:00"
        },
        {
            "ann_no": "ANN20240701000002", 
            "title": "关于停电维修的定向通知",
            "push_scope": "1",
            "publish_time": "2024-07-01 14:30:00"
        }
    ]
    main_view.update_table(test_data)
    
    root.mainloop()