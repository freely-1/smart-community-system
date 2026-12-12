import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from tkinter import StringVar
from typing import List, Dict
from datetime import datetime, timedelta
import time
import threading
from datetime import datetime, date, time as dt_time, timedelta
import matplotlib.pyplot as plt
from datetime import date

plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

class ActivityMainView(tk.Frame):
    """活动管理主界面：包含工具栏、活动表格，集成创建/报名/统计入口"""

    def __init__(self, parent: tk.Frame):
        super().__init__(parent)
        self.parent = parent
        self.configure(bg='#f0f2f5')
        self.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # 窗口引用管理
        self.stat_form = None
        self.chart_window = None

        
        # 1. 工具栏：核心操作入口（样式优化）
        self._create_toolbar()

        # 2. 活动列表表格：展示活动核心信息
        self._create_table()

        # 控制器绑定（MVC分层：视图不处理业务逻辑，通过控制器交互）
        self.controller = None
        
        # 状态自动更新线程
        self.status_update_thread = None
        self.running = True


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

        # ① 创建活动按钮
        self.create_btn = tk.Button(left_frame, text="📝 创建活动", 
                                   **button_style,
                                   command=self._open_create_form)
        self.create_btn.pack(side=tk.LEFT, padx=3)
        self._bind_hover_effect(self.create_btn, hover_style, button_style)

        # ② 居民报名按钮
        self.signup_btn = tk.Button(left_frame, text="👥 居民报名", 
                                    **button_style,
                                    command=self._open_signup_form)
        self.signup_btn.pack(side=tk.LEFT, padx=3)
        self._bind_hover_effect(self.signup_btn, hover_style, button_style)

        # ③ 活动统计按钮
        self.stat_btn = tk.Button(left_frame, text="📊 活动统计", 
                                  **button_style,
                                  command=self._open_stat_form)
        self.stat_btn.pack(side=tk.LEFT, padx=3)
        self._bind_hover_effect(self.stat_btn, hover_style, button_style)

        # 右侧控件组
        right_frame = tk.Frame(self.toolbar, bg='white')
        right_frame.pack(side=tk.RIGHT, padx=15, pady=8)

        # ④ 刷新状态按钮
        self.refresh_btn = tk.Button(right_frame, text="🔄 刷新", 
                                    bg='white', fg='#52c41a',
                                    font=('Microsoft YaHei', 9, 'bold'),
                                    relief='raised', bd=1,
                                    cursor='hand2',
                                    command=self._refresh_status)
        self.refresh_btn.pack(side=tk.RIGHT, padx=(10, 0))
        self._bind_hover_effect(self.refresh_btn, {'bg': '#52c41a', 'fg': 'white'}, 
                               {'bg': 'white', 'fg': '#52c41a'})

        # ⑤ 排序方式选择
        self.sort_label = tk.Label(right_frame, text="排序方式:", 
                                  bg='white', fg='#595959',
                                  font=('Microsoft YaHei', 9))
        self.sort_label.pack(side=tk.RIGHT, padx=(20, 8))
        
        self.sort_var = tk.StringVar(value="activity_date")  # 默认按活动日期排序
        self.sort_combo = ttk.Combobox(
            right_frame, 
            textvariable=self.sort_var,
            values=["活动日期", "创建时间"],  # 显示中文
            state="readonly",
            width=12,
            font=('Microsoft YaHei', 9)
        )
        self.sort_combo.pack(side=tk.RIGHT, padx=5)
        self.sort_combo.bind('<<ComboboxSelected>>', self._on_sort_change)

    def _create_table(self):
        """创建活动表格"""
        # 表格标题
        table_title = tk.Label(self, text="活动列表", 
                              font=('Microsoft YaHei', 12, 'bold'),
                              bg='#f0f2f5',
                              fg='#262626')
        table_title.pack(anchor='w', pady=(0, 8))

        # 表格容器
        self.table_frame = tk.Frame(self, bg='white', relief='raised', bd=1)
        self.table_frame.pack(fill=tk.BOTH, expand=True, side=tk.TOP, pady=(0, 12))

        # 滚动条（垂直+水平，适配大量数据）
        self.v_scroll = ttk.Scrollbar(self.table_frame, orient=tk.VERTICAL)
        self.h_scroll = ttk.Scrollbar(self.table_frame, orient=tk.HORIZONTAL)

        # 表格列定义（按重要性排序）- 添加 created_time 列
        self.Columns = [
            "activity_no", "name", "activity_date",
            "location", "max_people", "current_people", "status", "created_time"
        ]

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

        self.activity_table = ttk.Treeview(
            self.table_frame,
            columns=self.Columns,
            show="headings",  # 隐藏默认索引列
            yscrollcommand=self.v_scroll.set,
            xscrollcommand=self.h_scroll.set,
            style="Treeview"
        )
        
        # 表格列配置（宽度适配内容，文字居中）
        self._config_table_columns()

        # 绑定滚动条
        self.v_scroll.config(command=self.activity_table.yview)
        self.h_scroll.config(command=self.activity_table.xview)
        
        # 使用grid布局实现更灵活的滚动条放置
        self.activity_table.grid(row=0, column=0, sticky='nsew')
        self.v_scroll.grid(row=0, column=1, sticky='ns')
        self.h_scroll.grid(row=1, column=0, sticky='ew', columnspan=2)
        
        # 配置grid权重
        self.table_frame.grid_rowconfigure(0, weight=1)
        self.table_frame.grid_columnconfigure(0, weight=1)

        # 状态栏
        self.status_bar = tk.Label(self, text="就绪", 
                                  bg='#f0f2f5', fg='#595959',
                                  font=('Microsoft YaHei', 8),
                                  relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(fill=tk.X, pady=(5, 0))

    def _bind_hover_effect(self, widget, hover_style, normal_style):
        """绑定鼠标悬停效果"""
        def on_enter(e):
            widget.config(**hover_style)
        
        def on_leave(e):
            widget.config(**normal_style)
        
        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)

    def _config_table_columns(self):
        """配置表格列标题、宽度与对齐方式"""
        column_settings = [
            ("activity_no", "活动编号", 180, tk.CENTER),
            ("name", "活动名称", 220, tk.CENTER),
            ("activity_date", "活动日期", 120, tk.CENTER),
            ("location", "活动地点", 150, tk.CENTER),
            ("max_people", "人数上限", 90, tk.CENTER),
            ("current_people", "当前报名", 90, tk.CENTER),
            ("status", "活动状态", 100, tk.CENTER),
            ("created_time", "创建时间", 150, tk.CENTER)  # 新增创建时间列
        ]
        for col, text, width, anchor in column_settings:
            self.activity_table.heading(col, text=text, anchor=anchor)
            self.activity_table.column(col, width=width, anchor=anchor, minwidth=width//2)

    def set_controller(self, controller):
        """绑定控制器：由外部调用，建立视图与控制器的通信"""
        self.controller = controller
        # 启动状态自动更新线程
        self._start_status_auto_update()

    def _start_status_auto_update(self):
        """启动状态自动更新线程"""
        def update_loop():
            while self.running:
                try:
                    if self.controller:
                        # 每分钟检查一次活动状态
                        self.controller.auto_update_activity_status()
                    time.sleep(60)  # 60秒检查一次
                except Exception as e:
                    print(f"状态更新线程错误: {e}")
                    time.sleep(60)
        
        self.status_update_thread = threading.Thread(target=update_loop, daemon=True)
        self.status_update_thread.start()

    def stop_auto_update(self):
        """停止自动状态更新"""
        self.running = False

    def update_table(self, activity_data: List[Dict[str, any]]):
        """更新表格数据：接收控制器传递的格式化数据，刷新界面"""
        # 保存当前选择
        selected_items = self.activity_table.selection()
        selected_id = None
        if selected_items:
            selected_id = self.activity_table.item(selected_items[0])['values'][0]
        
        # 清空现有数据
        for item in self.activity_table.get_children():
            self.activity_table.delete(item)

        # 插入新数据
        for data in activity_data:
            item_id = self.activity_table.insert(
                "", tk.END,  # 插入到表格末尾
                values=( 
                    data["activity_no"], 
                    data["name"], 
                    data["activity_date"], 
                    data["location"], 
                    data["max_people"], 
                    data["current_people"], 
                    data["status_text"],
                    data.get("created_time", "未知")  # 添加创建时间，默认为"未知"
                )
            )
            
            # 根据状态设置行颜色
            status = data.get("status", 0)
            if status == 1:  # 报名中
                self.activity_table.tag_configure('报名中', background="#eeffdc")
                self.activity_table.item(item_id, tags=('报名中',))
            elif status == 2:  # 进行中
                self.activity_table.tag_configure('进行中', background='#e6f7ff')
                self.activity_table.item(item_id, tags=('进行中',))
            elif status == 3:  # 已结束
                self.activity_table.tag_configure('已结束', background="#ffe7e7")
                self.activity_table.item(item_id, tags=('已结束',))
            elif status == 4:  # 已取消
                self.activity_table.tag_configure('已取消', background="#7d7171")
                self.activity_table.item(item_id, tags=('已取消',))
            
            # 恢复之前的选择
            if selected_id and data["activity_no"] == selected_id:
                self.activity_table.selection_set(item_id)
                self.activity_table.see(item_id)
        
        # 更新状态栏
        self.status_bar.config(text=f"共 {len(activity_data)} 个活动")
    
    def _on_sort_change(self, event=None):
        """排序方式改变时的回调"""
        if self.controller:
            # 将中文选项映射到英文字段名
            sort_mapping = {
                "活动日期": "activity_date",
                "创建时间": "created_time"
            }
            sort_method = sort_mapping.get(self.sort_var.get(), "activity_date")
            self.controller.set_sort_method(sort_method)
            self.controller._refresh_activity_table()

    def _refresh_status(self):
        """手动刷新活动状态"""
        if self.controller:
            self.refresh_btn.config(state=tk.DISABLED)
            self.controller.auto_update_activity_status()
            self.status_bar.config(text="刷新完成")
            self.after(1000, lambda: self.refresh_btn.config(state=tk.NORMAL))

    # ---表单弹窗：创建活动---
    def _open_create_form(self):
        """打开发布活动表单：传递数据给控制器处理"""
        if self.controller:
            create_form = CreateActivityForm(self.parent)
            create_form.set_confirm_callback(self.controller.handle_create_activity)

    # ---表单弹窗：居民报名---
    def _open_signup_form(self):
        """打开居民报名表单：需先选中活动，传递活动编号"""
        selected_items = self.activity_table.selection()
        if not selected_items:
            messagebox.showwarning("操作提示", "请先在表格中选中要报名的活动")  
            return  

        # 获取选中活动的编号（表格第一列）  
        selected_activity_no = self.activity_table.item(selected_items[0])["values"][0]  
        
        # 检查活动是否允许报名
        if self.controller:
            # 检查是否在主控制器环境中（即居民登录状态）
            if hasattr(self.controller, 'main_controller') and self.controller.main_controller:
                main_controller = self.controller.main_controller
                # 检查是否是居民角色且有居民信息
                if (hasattr(main_controller, 'current_role') and main_controller.current_role == "resident" 
                    and hasattr(main_controller, 'current_resident_info') and main_controller.current_resident_info):
                    
                    # 直接使用登录居民的信息，无需输入身份证号
                    self._show_quick_signup_form(
                        selected_activity_no, 
                        main_controller.current_resident_info['id_card']
                    )
                    return
            
            # 如果是管理员或其他情况，使用原来的简单表单
            activity_info = self.controller.get_activity_info(selected_activity_no)
            if activity_info:
                status = activity_info.get("status", 0)
                activity_date_value = activity_info.get("activity_date")
                
                # 检查活动状态和报名截止时间
                if status != 1:  # 不是"报名中"状态
                    messagebox.showwarning("报名失败", "该活动当前不接受报名")
                    return
                
                # 修复：检查是否在报名截止时间前（活动开始前1小时）
                try:
                    # 处理日期类型
                    activity_date = None
                    if isinstance(activity_date_value, str):
                        # 如果是字符串，解析为日期
                        from datetime import datetime as dt
                        try:
                            # 先尝试解析带时间的格式（去掉时间范围部分）
                            # 假设格式为 "2025-12-19 09:00-17:00"，我们只取日期和时间开始部分
                            if " " in activity_date_value and "-" in activity_date_value.split(" ")[1]:
                                date_part = activity_date_value.split(" ")[0]
                                activity_date = dt.strptime(date_part, "%Y-%m-%d").date()
                            else:
                                activity_date = dt.strptime(activity_date_value, "%Y-%m-%d").date()
                        except ValueError:
                            try:
                                activity_date = dt.strptime(activity_date_value, "%Y/%m/%d").date()
                            except ValueError:
                                messagebox.showerror("错误", f"无法解析活动日期格式: {activity_date_value}")
                                return
                    elif hasattr(activity_date_value, 'date'):
                        # 如果是 datetime 对象
                        activity_date = activity_date_value.date()
                    elif hasattr(activity_date_value, 'strftime'):
                        # 如果是 date 对象
                        activity_date = activity_date_value
                    else:
                        messagebox.showerror("错误", f"未知的日期格式: {type(activity_date_value)}")
                        return
                    
                    # 现在检查报名截止时间
                    if self.controller.is_signup_period_over(activity_date):
                        messagebox.showwarning("报名失败", "该活动已超过报名截止时间（活动开始前1小时）")
                        return
                    
                except Exception as e:
                    print(f"检查报名截止时间出错: {e}")
                    messagebox.showerror("错误", f"检查报名截止时间时出错: {str(e)}")
                    return
                

    def _show_quick_signup_form(self, activity_no, resident_id_card):
        """显示快速报名表单（自动填充身份证）"""
        # 创建弹窗
        dialog = tk.Toplevel(self)
        dialog.title("活动报名")
        dialog.geometry("400x300")
        dialog.configure(bg='#f0f2f5')
        dialog.resizable(False, False)
        
        # 居中显示
        dialog.transient(self.master)
        dialog.grab_set()
        
        # 标题
        title_frame = tk.Frame(dialog, bg='#2c3e50')
        title_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(title_frame, text="🎯 活动报名", 
                font=('Microsoft YaHei', 14, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=12)
        
        # 活动信息
        info_frame = tk.Frame(dialog, bg='#f0f2f5')
        info_frame.pack(fill='x', padx=20, pady=(0, 15))
        
        tk.Label(info_frame, text=f"活动编号: {activity_no}", 
                font=('Microsoft YaHei', 10),
                bg='#f0f2f5', fg='#262626').pack(anchor='w')
        
        # 显示居民信息
        if self.controller and hasattr(self.controller, 'main_controller'):
            main_controller = self.controller.main_controller
            if hasattr(main_controller, 'current_resident_info'):
                resident_info = main_controller.current_resident_info
                tk.Label(info_frame, text=f"居民姓名: {resident_info.get('name', '')}", 
                        font=('Microsoft YaHei', 10),
                        bg='#f0f2f5', fg='#262626').pack(anchor='w')
                
                # 显示脱敏的身份证号
                masked_id = resident_info.get('id_card', '')[:4] + "**********" + resident_info.get('id_card', '')[-4:]
                tk.Label(info_frame, text=f"身份证号: {masked_id}", 
                        font=('Microsoft YaHei', 10),
                        bg='#f0f2f5', fg='#262626').pack(anchor='w')
        
        # 确认提示
        confirm_frame = tk.Frame(dialog, bg='#f0f2f5')
        confirm_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(confirm_frame, text="确定要报名此活动吗？", 
                font=('Microsoft YaHei', 11, 'bold'),
                bg='#f0f2f5', fg='#1890ff').pack()
        
        # 报名按钮
        def submit_quick_signup():
            try:
                if self.controller and hasattr(self.controller, 'handle_signup_activity'):
                    success, message = self.controller.handle_signup_activity(
                        id_card=resident_id_card,     # 自动使用登录居民的身份证
                        activity_no=activity_no        # 活动编号
                    )
                    
                    if success:
                        dialog.destroy()
                        # 刷新活动列表
                        if hasattr(self.controller, '_refresh_activity_table'):
                            self.controller._refresh_activity_table()
                    else:
                        # 报名失败时不关闭窗口，显示错误信息
                        error_label = tk.Label(confirm_frame, text=message, 
                                            font=('Microsoft YaHei', 10),
                                            bg='#f0f2f5', fg='red')
                        error_label.pack(pady=(5, 0))
                else:
                    messagebox.showerror("错误", "系统错误：无法连接到报名服务")
            except Exception as e:
                messagebox.showerror("错误", f"报名过程中出错: {str(e)}")
        
        btn_frame = tk.Frame(dialog, bg='#f0f2f5')
        btn_frame.pack(fill='x', padx=20, pady=15)
        
        submit_btn = tk.Button(btn_frame, text="确认报名", 
                            bg='#1890ff', fg='white',
                            font=('Microsoft YaHei', 10, 'bold'),
                            relief='raised', bd=2,
                            cursor='hand2',
                            command=submit_quick_signup,
                            width=12)
        submit_btn.pack(side=tk.LEFT, padx=5)
        
        def on_submit_enter(e):
            submit_btn.config(bg='#40a9ff')
        
        def on_submit_leave(e):
            submit_btn.config(bg='#1890ff')
        
        submit_btn.bind("<Enter>", on_submit_enter)
        submit_btn.bind("<Leave>", on_submit_leave)
        
        # 取消按钮
        cancel_btn = tk.Button(btn_frame, text="取消", 
                            bg='white', fg='#595959',
                            font=('Microsoft YaHei', 10),
                            relief='raised', bd=1,
                            command=dialog.destroy,
                            width=12)
        cancel_btn.pack(side=tk.RIGHT, padx=5)
        
        def on_cancel_enter(e):
            cancel_btn.config(bg='#f5f5f5')
        
        def on_cancel_leave(e):
            cancel_btn.config(bg='white')
        
        cancel_btn.bind("<Enter>", on_cancel_enter)
        cancel_btn.bind("<Leave>", on_cancel_leave)
        
        # 绑定回车键
        dialog.bind('<Return>', lambda e: submit_quick_signup())

    # --- 表单弹窗：活动统计 ---  
    def _open_stat_form(self):  
        """打开活动统计表单"""
        if self.controller:  
            # 如果已有统计表单，先关闭
            if self.stat_form and self.stat_form.winfo_exists():
                self.stat_form.destroy()
            
            # 创建新表单
            self.stat_form = ActivityStatForm(self.parent)  
            self.stat_form.set_confirm_callback(self.controller.handle_activity_stat)
            
            # 绑定关闭事件
            self.stat_form.protocol("WM_DELETE_WINDOW", self._on_stat_form_close)

    def _on_stat_form_close(self):
        """统计表单关闭时的处理"""
        if self.stat_form:
            self.stat_form.destroy()
            self.stat_form = None

    def cleanup(self):
        """清理资源"""
        # 停止状态更新线程
        self.stop_auto_update()
        
        # 关闭统计表单
        if self.stat_form and self.stat_form.winfo_exists():
            self.stat_form.destroy()
            self.stat_form = None
        
        # 关闭图表窗口
        if hasattr(self, 'chart_window') and self.chart_window and self.chart_window.winfo_exists():
            self.chart_window.destroy()
            self.chart_window = None


# 表单1：创建活动（Toplevel弹窗）  
class CreateActivityForm(tk.Toplevel):  
    def __init__(self, parent: tk.Tk):  
        super().__init__(parent)  
        self.title("创建社区活动")  
        self.geometry("720x650")
        self.configure(bg='#f0f2f5')
        self.transient(parent)  # 依附主窗口，主窗口关闭时表单同步关闭  
        self.grab_set()  # 锁定焦点，仅允许操作当前表单  
        self.resizable(False, False)  # 禁止调整大小，确保布局不乱  

        # 标题区域
        title_frame = tk.Frame(self, bg='#2c3e50')
        title_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(title_frame, text="📝 创建新活动", 
                font=('Microsoft YaHei', 16, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=12)

        # 表单容器：统一管理控件，便于对齐  
        self.form_container = tk.Frame(self, bg='#f0f2f5')
        self.form_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        # 1. 活动名称（必填，带*标识）  
        self.name_var = StringVar()  
        self._add_entry(  
            row=0,  
            label_text="活动名称*（≤50字）:",  
            var=self.name_var,  
            width=45  
        )

        # 2. 活动日期（必填，日期选择器）
        self.date_label = tk.Label(self.form_container, 
                                  text="活动日期*（不早于今天）:", 
                                  bg='#f0f2f5', fg='#262626',
                                  font=('Microsoft YaHei', 10))
        self.date_label.grid(row=1, column=0, sticky=tk.W, padx=5, pady=8)
        
        # 创建日期选择框架
        self.date_frame = tk.Frame(self.form_container, bg='white', relief='solid', bd=1)
        self.date_frame.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=5, pady=8)
        
        # 年、月、日选择框
        self.year_var = tk.StringVar(value=str(date.today().year))
        self.month_var = tk.StringVar(value=str(date.today().month))
        self.day_var = tk.StringVar(value=str(date.today().day))
        
        # 年份选择（当前年份到后5年）
        years = [str(year) for year in range(date.today().year, date.today().year + 6)]
        self.year_combo = ttk.Combobox(self.date_frame, textvariable=self.year_var, 
                                      values=years, width=6, state="readonly",
                                      font=('Microsoft YaHei', 9))
        self.year_combo.grid(row=0, column=0, padx=(8, 5), pady=5)
        tk.Label(self.date_frame, text="年", bg='white').grid(row=0, column=1, padx=(0, 5))
        
        # 月份选择
        months = [str(month).zfill(2) for month in range(1, 13)]
        self.month_combo = ttk.Combobox(self.date_frame, textvariable=self.month_var, 
                                       values=months, width=4, state="readonly",
                                       font=('Microsoft YaHei', 9))
        self.month_combo.grid(row=0, column=2, padx=(0, 5), pady=5)
        tk.Label(self.date_frame, text="月", bg='white').grid(row=0, column=3, padx=(0, 5))
        
        # 日期选择（动态更新）
        self.day_combo = ttk.Combobox(self.date_frame, textvariable=self.day_var, 
                                     width=4, state="readonly",
                                     font=('Microsoft YaHei', 9))
        self.day_combo.grid(row=0, column=4, padx=(0, 5), pady=5)
        tk.Label(self.date_frame, text="日", bg='white').grid(row=0, column=5)
        
        # 绑定事件，当年月变化时更新日期选项
        self.year_combo.bind('<<ComboboxSelected>>', self._update_days)
        self.month_combo.bind('<<ComboboxSelected>>', self._update_days)
        
        # 初始化日期选项
        self._update_days()

        # 3. 活动开始时间
        self.start_time_label = tk.Label(self.form_container, 
                                        text="活动开始时间*:", 
                                        bg='#f0f2f5', fg='#262626',
                                        font=('Microsoft YaHei', 10))
        self.start_time_label.grid(row=2, column=0, sticky=tk.W, padx=5, pady=8)
        
        # 创建时间选择框架
        self.start_time_frame = tk.Frame(self.form_container, bg='white', relief='solid', bd=1)
        self.start_time_frame.grid(row=2, column=1, sticky=(tk.W, tk.E), padx=5, pady=8)
        
        # 小时选择（8:00 - 20:00）
        self.start_hour_var = tk.StringVar(value="09")
        start_hours = [str(hour).zfill(2) for hour in range(8, 21)]  # 8点到20点
        self.start_hour_combo = ttk.Combobox(self.start_time_frame, textvariable=self.start_hour_var, 
                                      values=start_hours, width=4, state="readonly",
                                      font=('Microsoft YaHei', 9))
        self.start_hour_combo.grid(row=0, column=0, padx=(8, 5), pady=5)
        tk.Label(self.start_time_frame, text="时", bg='white').grid(row=0, column=1, padx=(0, 5))
        
        # 分钟选择
        self.start_minute_var = tk.StringVar(value="00")
        start_minutes = [str(minute).zfill(2) for minute in range(0, 60, 15)]  # 每15分钟一个选项
        self.start_minute_combo = ttk.Combobox(self.start_time_frame, textvariable=self.start_minute_var, 
                                        values=start_minutes, width=4, state="readonly",
                                        font=('Microsoft YaHei', 9))
        self.start_minute_combo.grid(row=0, column=2, padx=(0, 5), pady=5)
        tk.Label(self.start_time_frame, text="分", bg='white').grid(row=0, column=3)

        # 4. 活动结束时间
        self.end_time_label = tk.Label(self.form_container, 
                                      text="活动结束时间*:", 
                                      bg='#f0f2f5', fg='#262626',
                                      font=('Microsoft YaHei', 10))
        self.end_time_label.grid(row=3, column=0, sticky=tk.W, padx=5, pady=8)
        
        # 创建时间选择框架
        self.end_time_frame = tk.Frame(self.form_container, bg='white', relief='solid', bd=1)
        self.end_time_frame.grid(row=3, column=1, sticky=(tk.W, tk.E), padx=5, pady=8)
        
        # 小时选择（9:00 - 22:00）
        self.end_hour_var = tk.StringVar(value="17")
        end_hours = [str(hour).zfill(2) for hour in range(9, 23)]  # 9点到22点
        self.end_hour_combo = ttk.Combobox(self.end_time_frame, textvariable=self.end_hour_var, 
                                      values=end_hours, width=4, state="readonly",
                                      font=('Microsoft YaHei', 9))
        self.end_hour_combo.grid(row=0, column=0, padx=(8, 5), pady=5)
        tk.Label(self.end_time_frame, text="时", bg='white').grid(row=0, column=1, padx=(0, 5))
        
        # 分钟选择
        self.end_minute_var = tk.StringVar(value="00")
        end_minutes = [str(minute).zfill(2) for minute in range(0, 60, 15)]  # 每15分钟一个选项
        self.end_minute_combo = ttk.Combobox(self.end_time_frame, textvariable=self.end_minute_var, 
                                        values=end_minutes, width=4, state="readonly",
                                        font=('Microsoft YaHei', 9))
        self.end_minute_combo.grid(row=0, column=2, padx=(0, 5), pady=5)
        tk.Label(self.end_time_frame, text="分", bg='white').grid(row=0, column=3)

        # 5. 初始状态（必填，单选）
        self.status_var = tk.IntVar(value=-1) #无默认信息
        self.status_label = tk.Label(self.form_container, 
                                    text="初始状态：", 
                                    bg='#f0f2f5', fg='#262626',
                                    font=('Microsoft YaHei', 10))
        self.status_label.grid(row=4, column=0, sticky=tk.W, padx=5, pady=8)
        
        status_frame = tk.Frame(self.form_container, bg='#f0f2f5')
        status_frame.grid(row=4, column=1, sticky=tk.W, padx=5, pady=8)
        
        self.status_0 = tk.Radiobutton(
            status_frame,
            text="未开始（暂不开放报名）",
            variable=self.status_var,
            value=0,
            command=self._on_status_change,  # 添加状态变化回调
            bg='#f0f2f5', fg='#262626',
            font=('Microsoft YaHei', 9),
            selectcolor='#f0f2f5'
        )
        self.status_0.pack(side=tk.LEFT, padx=(0, 20))
        
        self.status_1 = tk.Radiobutton(
            status_frame,
            text="报名中（立即开放报名）",
            variable=self.status_var,
            value=1,
            command=self._on_status_change,  # 添加状态变化回调
            bg='#f0f2f5', fg='#262626',
            font=('Microsoft YaHei', 9),
            selectcolor='#f0f2f5'
        )
        self.status_1.pack(side=tk.LEFT)

        # 6. 开放报名时间设置（初始隐藏）
        self.signup_time_label = tk.Label(self.form_container, 
                                         text="开放报名时间*:", 
                                         bg='#f0f2f5', fg='#262626',
                                         font=('Microsoft YaHei', 10))
        self.signup_time_label.grid(row=5, column=0, sticky=tk.W, padx=5, pady=8)
        
        # 创建开放报名时间选择框架（包含日期和时间）
        self.signup_frame = tk.Frame(self.form_container, bg='white', relief='solid', bd=1)
        self.signup_frame.grid(row=5, column=1, columnspan=2, sticky=(tk.W, tk.E), padx=5, pady=8)
        
        # 开放报名日期选择（从今天到活动开始前一天）
        tk.Label(self.signup_frame, text="日期:", bg='white').grid(row=0, column=0, padx=(8, 5), pady=5)
        
        self.signup_date_var = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        self.signup_date_combo = ttk.Combobox(self.signup_frame, textvariable=self.signup_date_var, 
                                            width=12, state="readonly",
                                            font=('Microsoft YaHei', 9))
        self.signup_date_combo.grid(row=0, column=1, padx=(0, 15), pady=5)
        
        # 开放报名时间选择
        self.signup_hour_var = tk.StringVar(value="00")
        signup_hours = [str(hour).zfill(2) for hour in range(0, 24)]  # 0点到23点
        self.signup_hour_combo = ttk.Combobox(self.signup_frame, textvariable=self.signup_hour_var, 
                                      values=signup_hours, width=4, state="readonly",
                                      font=('Microsoft YaHei', 9))
        self.signup_hour_combo.grid(row=0, column=2, padx=(0, 5), pady=5)
        tk.Label(self.signup_frame, text="时", bg='white').grid(row=0, column=3, padx=(0, 5))
        
        self.signup_minute_var = tk.StringVar(value="00")
        signup_minutes = [str(minute).zfill(2) for minute in range(0, 60, 15)]  # 每15分钟一个选项
        self.signup_minute_combo = ttk.Combobox(self.signup_frame, textvariable=self.signup_minute_var, 
                                        values=signup_minutes, width=4, state="readonly",
                                        font=('Microsoft YaHei', 9))
        self.signup_minute_combo.grid(row=0, column=4, padx=(0, 5), pady=5)
        tk.Label(self.signup_frame, text="分", bg='white').grid(row=0, column=5)
        
        # 绑定活动日期变化事件，更新开放报名日期选项
        self.year_combo.bind('<<ComboboxSelected>>', self._update_signup_dates)
        self.month_combo.bind('<<ComboboxSelected>>', self._update_signup_dates)
        self.day_combo.bind('<<ComboboxSelected>>', self._update_signup_dates)
        
        # 初始化开放报名日期选项
        self._update_signup_dates()
        
        # 初始隐藏开放报名时间设置
        self._hide_signup_time()

        # 7. 活动地点（必填）
        self.location_var = StringVar()
        self._add_entry(
            row=6,
            label_text="活动地点*（≤30字）:",
            var=self.location_var,
            width=45
        )

        # 8. 人数上限（必填）
        self.max_var = StringVar()
        self._add_entry(
            row=7,
            label_text="人数上限*（≥5人）:",
            var=self.max_var,
            width=45
        )

        # 9. 活动描述（可选，多行输入）
        self.desc_label = tk.Label(self.form_container, 
                                  text="活动描述（≤200字）：", 
                                  bg='#f0f2f5', fg='#262626',
                                  font=('Microsoft YaHei', 10))
        self.desc_label.grid(row=8, column=0, sticky=tk.NW, padx=5, pady=8)
        
        self.desc_text = tk.Text(self.form_container, width=45, height=5, wrap=tk.WORD,
                                font=('Microsoft YaHei', 9),
                                relief='solid', bd=1)
        self.desc_text.grid(row=8, column=1, columnspan=2, padx=5, pady=8)
        
        # 10. 报名截止时间说明
        self.deadline_label = tk.Label(
            self.form_container, 
            text="💡 说明：报名将在活动开始前1小时自动截止",
            bg='#f0f2f5', fg='#595959',
            font=('Microsoft YaHei', 9)
        )
        self.deadline_label.grid(row=9, column=0, columnspan=3, sticky=tk.W, padx=5, pady=5)

        # 11. 操作按钮（确认/取消）
        self.btn_container = tk.Frame(self.form_container, bg='#f0f2f5')
        self.btn_container.grid(row=10, column=1, pady=15)
        
        # 确认按钮
        self.confirm_btn = tk.Button(self.btn_container, text="确认创建", 
                                    bg='#1890ff', fg='white',
                                    font=('Microsoft YaHei', 10, 'bold'),
                                    relief='raised', bd=2,
                                    cursor='hand2',
                                    command=self._confirm_create)
        self.confirm_btn.grid(row=0, column=0, padx=15)
        
        def on_confirm_enter(e):
            self.confirm_btn.config(bg='#40a9ff')
        
        def on_confirm_leave(e):
            self.confirm_btn.config(bg='#1890ff')
        
        self.confirm_btn.bind("<Enter>", on_confirm_enter)
        self.confirm_btn.bind("<Leave>", on_confirm_leave)
        
        # 取消按钮
        self.cancel_btn = tk.Button(self.btn_container, text="取消", 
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

        # 回调函数：传递表单数据给控制器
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
    
    def _on_status_change(self):
        """状态变化回调：根据选择的状态显示或隐藏开放报名时间设置"""
        if self.status_var.get() == 0:  # 未开始（暂不开放报名）
            self._show_signup_time()
        else:  # 报名中（立即开放报名）
            self._hide_signup_time()
    
    def _show_signup_time(self):
        """显示开放报名时间设置"""
        self.signup_time_label.grid()
        self.signup_frame.grid()
    
    def _hide_signup_time(self):
        """隐藏开放报名时间设置"""
        self.signup_time_label.grid_remove()
        self.signup_frame.grid_remove()
    
    def _update_days(self, event=None):
        """根据选择的年月更新日期选项"""
        try:
            year = int(self.year_var.get())
            month = int(self.month_var.get())
            
            # 计算该月的天数
            if month in [1, 3, 5, 7, 8, 10, 12]:
                days_in_month = 31
            elif month in [4, 6, 9, 11]:
                days_in_month = 30
            else:  # 2月
                # 闰年判断
                if (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0):
                    days_in_month = 29
                else:
                    days_in_month = 28
            
            # 生成日期选项
            days = [str(day).zfill(2) for day in range(1, days_in_month + 1)]
            self.day_combo.config(values=days)
            
            # 如果当前选择的日期超过新月份的天数，重置为1号
            current_day = int(self.day_var.get()) if self.day_var.get().isdigit() else 1
            if current_day > days_in_month:
                self.day_var.set("01")
            elif not self.day_var.get() or int(self.day_var.get()) < 1:
                self.day_var.set("01")
                
        except ValueError:
            # 如果输入无效，使用默认值
            self.year_var.set(str(date.today().year))
            self.month_var.set(str(date.today().month))
            self.day_var.set(str(date.today().day))
    
    def _update_signup_dates(self, event=None):
        """更新开放报名日期选项（从今天到活动开始前一天）"""
        try:
            # 获取活动日期
            year = int(self.year_var.get())
            month = int(self.month_var.get())
            day = int(self.day_var.get())
            activity_date = date(year, month, day)
            
            # 生成从今天到活动开始前一天的日期列表
            today = date.today()
            signup_dates = []
            current_date = today
            while current_date < activity_date:
                signup_dates.append(current_date.strftime("%Y-%m-%d"))
                current_date += timedelta(days=1)
            
            # 更新下拉框选项
            self.signup_date_combo.config(values=signup_dates)
            
            # 如果没有选项，设置为今天
            if not signup_dates:
                self.signup_date_var.set(today.strftime("%Y-%m-%d"))
            elif self.signup_date_var.get() not in signup_dates:
                self.signup_date_var.set(signup_dates[0])
                
        except ValueError:
            # 如果日期无效，设置为今天
            self.signup_date_var.set(date.today().strftime("%Y-%m-%d"))

    def _add_entry(self, row: int, label_text: str, var: StringVar, width: int):
        """通用输入框创建函数：减少重复代码，统一样式""" 
        label = tk.Label(self.form_container, text=label_text, 
                        bg='#f0f2f5', fg='#262626',
                        font=('Microsoft YaHei', 10))
        label.grid(row=row, column=0, sticky=tk.W, padx=5, pady=8)
        
        entry = tk.Entry(self.form_container, textvariable=var, width=width,
                        font=('Microsoft YaHei', 9),
                        relief='solid', bd=1)
        entry.grid(row=row, column=1, padx=5, pady=8)

    def set_confirm_callback(self, callback):
        """绑定确认回调函数：由视图调用""" 
        self.confirm_callback = callback

    def _confirm_create(self):
        """表单校验：验证输入合法性，传递数据给控制器"""
        print("调试：开始验证表单")
        
        # 获取表单数据
        name = self.name_var.get().strip()
        print(f"调试：活动名称 = '{name}'")

        # 从日期选择器获取日期
        try:
            year = int(self.year_var.get())
            month = int(self.month_var.get())
            day = int(self.day_var.get())
            activity_date = date(year, month, day)
            
            # 获取开始时间
            start_hour = int(self.start_hour_var.get())
            start_minute = int(self.start_minute_var.get())
            
            # 获取结束时间
            end_hour = int(self.end_hour_var.get())
            end_minute = int(self.end_minute_var.get())
            
            # 检查状态是否已选择
            current_status = self.status_var.get()
            print(f"调试：当前状态值 = {current_status}")
            
            if current_status == -1:
                print("调试：状态未选择，准备弹出错误提示")
                # 创建模态警告窗口
                warning_window = tk.Toplevel(self)
                warning_window.title("输入错误")
                warning_window.geometry("300x150")
                warning_window.configure(bg='#f0f2f5')
                warning_window.transient(self)  # 依附于主窗口
                warning_window.grab_set()  # 锁定焦点，阻止操作主窗口
                
                # 居中显示
                warning_window.update_idletasks()
                x = (warning_window.winfo_screenwidth() - warning_window.winfo_width()) // 2
                y = (warning_window.winfo_screenheight() - warning_window.winfo_height()) // 2
                warning_window.geometry(f"+{x}+{y}")
                
                # 添加警告内容
                tk.Label(warning_window, text="请选择活动初始状态", 
                        font=('Microsoft YaHei', 12), 
                        bg='#f0f2f5', fg='red').pack(pady=20)
                tk.Label(warning_window, text="（是否开放报名）",
                        bg='#f0f2f5', fg='#595959').pack(pady=5)
                
                # 确认按钮
                tk.Button(warning_window, text="确定", 
                         bg='#1890ff', fg='white',
                         command=warning_window.destroy).pack(pady=10)
                
                print("调试：错误提示已显示")
                return
                
            status = current_status
            print(f"调试：选择的状态 = {status}")
            
            # 根据状态决定开放报名时间
            if status == 0:  # 未开始，需要获取开放报名时间
                signup_date_str = self.signup_date_var.get()
                signup_date = datetime.strptime(signup_date_str, "%Y-%m-%d").date()
                signup_hour = int(self.signup_hour_var.get())
                signup_minute = int(self.signup_minute_var.get())
            else:  # 报名中，立即开放报名
                signup_date = date.today()
                signup_hour = datetime.now().hour
                signup_minute = datetime.now().minute
            
        except ValueError as e:
            print(f"调试：日期时间解析错误: {e}")
            self._show_modal_warning("请选择有效的活动日期和时间")
            return

        location = self.location_var.get().strip()
        max_str = self.max_var.get().strip()
        description = self.desc_text.get("1.0", tk.END).strip()

        # 1. 非空校验
        if not name:
            self._show_modal_warning("活动名称不能为空")
            return
        if not location:
            self._show_modal_warning("活动地点不能为空")
            return
        if not max_str:
            self._show_modal_warning("人数上限不能为空")
            return

        # 2. 格式与范围校验
        if len(name) > 50:
            self._show_modal_warning("活动名称长度不能超过 50 字")
            return
        if len(location) > 30:
            self._show_modal_warning("活动地点长度不能超过 30 字")
            return
        if not max_str.isdigit() or int(max_str) < 5:
            self._show_modal_warning("人数上限需为≥5 的整数")
            return

        # 3. 日期校验：活动日期不早于当前日期
        if activity_date < date.today():
            self._show_modal_warning("活动日期不可早于当前日期！")
            return

        # 4. 时间逻辑校验
        activity_start_datetime = datetime.combine(activity_date, dt_time(start_hour, start_minute))
        activity_end_datetime = datetime.combine(activity_date, dt_time(end_hour, end_minute))
        signup_start_datetime = datetime.combine(signup_date, dt_time(signup_hour, signup_minute))
        
        if activity_end_datetime <= activity_start_datetime:
            self._show_modal_warning("活动结束时间必须晚于开始时间")
            return
            
        if signup_start_datetime >= activity_start_datetime:
            self._show_modal_warning("开放报名时间必须早于活动开始时间")
            return
            
        # 检查开放报名日期是否在合理范围内（仅对未开始状态检查）
        if status == 0:
            today = date.today()
            if signup_date < today:
                self._show_modal_warning("开放报名日期不能早于今天")
                return
            if signup_date >= activity_date:
                self._show_modal_warning("开放报名日期必须早于活动日期")
                return

        print("调试：所有验证通过，准备调用控制器")
        
        # 5. 传递数据给控制器
        if self.confirm_callback:
            try:
                self.confirm_callback(
                    name, activity_date, 
                    start_hour, start_minute,
                    end_hour, end_minute,
                    signup_date, signup_hour, signup_minute,
                    location, int(max_str), status, description
                )
                print("调试：控制器处理成功，关闭窗口")
                self.destroy()
            except Exception as e:
                print(f"调试：控制器处理失败: {e}")
                self._show_modal_error(f"活动创建出错：{str(e)}")

    def _show_modal_warning(self, message):
        """显示模态警告窗口"""
        warning_window = tk.Toplevel(self)
        warning_window.title("输入错误")
        warning_window.geometry("350x120")
        warning_window.configure(bg='#f0f2f5')
        warning_window.transient(self)  # 依附于主窗口
        warning_window.grab_set()  # 锁定焦点，阻止操作主窗口
        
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
        error_window.title("创建失败")
        error_window.geometry("400x120")
        error_window.configure(bg='#f0f2f5')
        error_window.transient(self)  # 依附于主窗口
        error_window.grab_set()  # 锁定焦点，阻止操作主窗口
        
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


# 表单 2：居民报名（Toplevel 弹窗）
class SignupActivityForm(tk.Toplevel):
    def __init__(self, parent: tk.Tk, activity_no: str):
        super().__init__(parent)
        self.title(f"居民报名 - 活动{activity_no}")
        self.geometry("400x200")
        self.configure(bg='#f0f2f5')
        self.transient(parent)
        self.grab_set()
        self.activity_no = activity_no  # 关联的活动编号（不可修改）

        # 标题
        title_frame = tk.Frame(self, bg='#2c3e50')
        title_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(title_frame, text=f"👥 居民报名", 
                font=('Microsoft YaHei', 14, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=12)

        # 表单容器
        self.form_container = tk.Frame(self, bg='#f0f2f5')
        self.form_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 标题
        title_label = tk.Label(self.form_container, text=f"活动编号：{activity_no}", 
                              font=('Microsoft YaHei', 11, 'bold'),
                              bg='#f0f2f5', fg='#262626')
        title_label.pack(pady=(0, 15))

        # 居民身份证号（必填）
        tk.Label(self.form_container, text="居民身份证号（18位）:", 
                bg='#f0f2f5', fg='#595959',
                font=('Microsoft YaHei', 9)).pack(pady=(0, 5))
        
        self.id_var = tk.StringVar()
        self.id_entry = tk.Entry(self.form_container, textvariable=self.id_var, 
                                width=30, font=('Microsoft YaHei', 10),
                                relief='solid', bd=1)
        self.id_entry.pack(pady=(0, 15))
        self.id_entry.focus_set()

        # 操作按钮
        btn_frame = tk.Frame(self.form_container, bg='#f0f2f5')
        btn_frame.pack()
        
        self.confirm_btn = tk.Button(btn_frame, text="确认报名", 
                                    bg='#1890ff', fg='white',
                                    font=('Microsoft YaHei', 10, 'bold'),
                                    relief='raised', bd=2,
                                    cursor='hand2',
                                    command=self._confirm_signup)
        self.confirm_btn.pack(side=tk.LEFT, padx=10)
        
        def on_confirm_enter(e):
            self.confirm_btn.config(bg='#40a9ff')
        
        def on_confirm_leave(e):
            self.confirm_btn.config(bg='#1890ff')
        
        self.confirm_btn.bind("<Enter>", on_confirm_enter)
        self.confirm_btn.bind("<Leave>", on_confirm_leave)
        
        self.cancel_btn = tk.Button(btn_frame, text="取消", 
                                   bg='white', fg='#595959',
                                   font=('Microsoft YaHei', 10),
                                   relief='raised', bd=1,
                                   command=self.destroy)
        self.cancel_btn.pack(side=tk.LEFT, padx=10)
        
        def on_cancel_enter(e):
            self.cancel_btn.config(bg='#f5f5f5')
        
        def on_cancel_leave(e):
            self.cancel_btn.config(bg='white')
        
        self.cancel_btn.bind("<Enter>", on_cancel_enter)
        self.cancel_btn.bind("<Leave>", on_cancel_leave)

        # 回调函数
        self.confirm_callback = None
        
        # 绑定回车键
        self.bind('<Return>', lambda e: self._confirm_signup())
        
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

    def set_confirm_callback(self, callback):
        self.confirm_callback = callback

    def _confirm_signup(self):
        """校验身份证号，传递数据给控制器"""
        id_card = self.id_var.get().strip()
        if not id_card:
            messagebox.showwarning("输入错误", "居民身份证号不能为空")
            return
        if len(id_card) != 18:
            messagebox.showwarning("输入错误", "居民身份证号需为 18 位，请检查")
            return
        if self.confirm_callback:
            self.confirm_callback(id_card, self.activity_no)
        self.destroy()


# 表单 3：活动统计（简化的弹窗，集成 Matplotlib 图表）
class ActivityStatForm(tk.Toplevel):
    def __init__(self, parent: tk.Tk):
        super().__init__(parent)
        self.title("社区活动数据统计")
        self.geometry("400x300")
        self.configure(bg='#f0f2f5')
        self.transient(parent)
        self.grab_set()
        
        # 防止窗口被垃圾回收
        self.chart_window = None

        # 标题
        title_frame = tk.Frame(self, bg='#2c3e50')
        title_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(title_frame, text="📊 活动统计", 
                font=('Microsoft YaHei', 14, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=12)

        # 容器
        container = tk.Frame(self, bg='#f0f2f5')
        container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # 标题
        title_label = tk.Label(container, text="请选择统计类型：", 
                              font=('Microsoft YaHei', 12, 'bold'),
                              bg='#f0f2f5', fg='#262626')
        title_label.pack(pady=(0, 15))

        # 统计类型选择（单选）
        self.stat_type_var = tk.IntVar(value=0)
        
        self.type_0 = tk.Radiobutton(
            container,
            text="各活动报名人数对比（柱状图）",
            variable=self.stat_type_var,
            value=0,
            bg='#f0f2f5', fg='#262626',
            font=('Microsoft YaHei', 9),
            selectcolor='#f0f2f5'
        )
        self.type_0.pack(anchor=tk.W, pady=5)

        self.type_1 = tk.Radiobutton(
            container,
            text="已结束活动参与率趋势（折线图）",
            variable=self.stat_type_var,
            value=1,
            bg='#f0f2f5', fg='#262626',
            font=('Microsoft YaHei', 9),
            selectcolor='#f0f2f5'
        )
        self.type_1.pack(anchor=tk.W, pady=5)

        # 按钮
        btn_frame = tk.Frame(container, bg='#f0f2f5')
        btn_frame.pack(pady=20)
        
        self.confirm_btn = tk.Button(btn_frame, text="生成统计图表", 
                                    bg='#1890ff', fg='white',
                                    font=('Microsoft YaHei', 10, 'bold'),
                                    relief='raised', bd=2,
                                    cursor='hand2',
                                    command=self._confirm_stat)
        self.confirm_btn.pack(side=tk.LEFT, padx=10)
        
        def on_confirm_enter(e):
            self.confirm_btn.config(bg='#40a9ff')
        
        def on_confirm_leave(e):
            self.confirm_btn.config(bg='#1890ff')
        
        self.confirm_btn.bind("<Enter>", on_confirm_enter)
        self.confirm_btn.bind("<Leave>", on_confirm_leave)
        
        self.cancel_btn = tk.Button(btn_frame, text="取消", 
                                   bg='white', fg='#595959',
                                   font=('Microsoft YaHei', 10),
                                   relief='raised', bd=1,
                                   command=self.destroy)
        self.cancel_btn.pack(side=tk.LEFT, padx=10)
        
        def on_cancel_enter(e):
            self.cancel_btn.config(bg='#f5f5f5')
        
        def on_cancel_leave(e):
            self.cancel_btn.config(bg='white')
        
        self.cancel_btn.bind("<Enter>", on_cancel_enter)
        self.cancel_btn.bind("<Leave>", on_cancel_leave)

        # 回调函数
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
        self.geometry(f'+{x}+{y}')

    def set_confirm_callback(self, callback):
        self.confirm_callback = callback

    def _confirm_stat(self):
        """调用回调函数并关闭窗口"""
        stat_type = self.stat_type_var.get()
        
        if self.confirm_callback:
            # 先关闭选择窗口
            self.destroy()
            
            # 延迟创建图表窗口，确保选择窗口已完全关闭
            self.after(100, lambda: self._create_chart_window(stat_type))

    def _create_chart_window(self, stat_type):
        """创建图表窗口"""
        # 创建主窗口
        self.chart_window = tk.Toplevel()
        self.chart_window.title("活动统计图表")
        self.chart_window.geometry("1000x800")
        self.chart_window.configure(bg='#f0f2f5')
        
        # 设置窗口属性
        self.chart_window.protocol("WM_DELETE_WINDOW", self._on_chart_window_close)
        
        # 标题
        title_frame = tk.Frame(self.chart_window, bg='#2c3e50')
        title_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(title_frame, text="📈 活动统计图表", 
                font=('Microsoft YaHei', 16, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=12)
        
        # 创建主框架
        main_frame = tk.Frame(self.chart_window, bg='#f0f2f5')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # 创建Matplotlib图表
        self._create_matplotlib_chart(main_frame, stat_type)
        
        # 添加关闭按钮
        close_frame = tk.Frame(main_frame, bg='#f0f2f5')
        close_frame.pack(pady=10)
        
        close_btn = tk.Button(close_frame, text="关闭", 
                             bg='#1890ff', fg='white',
                             font=('Microsoft YaHei', 10, 'bold'),
                             relief='raised', bd=2,
                             cursor='hand2',
                             command=self._on_chart_window_close,
                             width=20)
        close_btn.pack()
        
        def on_close_enter(e):
            close_btn.config(bg='#40a9ff')
        
        def on_close_leave(e):
            close_btn.config(bg='#1890ff')
        
        close_btn.bind("<Enter>", on_close_enter)
        close_btn.bind("<Leave>", on_close_leave)
        
        # 窗口居中
        self._center_chart_window()

    def _create_matplotlib_chart(self, parent, stat_type):
        """创建Matplotlib图表"""
        try:
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
            
            # 设置中文字体
            plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
            plt.rcParams['axes.unicode_minus'] = False
            
            # 创建图形
            self.fig, self.ax = plt.subplots(figsize=(12, 7), dpi=100)
            
            # 调用控制器生成图表
            if self.confirm_callback:
                self.confirm_callback(stat_type, self.ax, self.fig)
            
            # 创建画布
            self.canvas = FigureCanvasTkAgg(self.fig, master=parent)
            self.canvas.draw()
            
            # 添加导航工具栏
            self.toolbar = NavigationToolbar2Tk(self.canvas, parent)
            self.toolbar.update()
            
            # 将画布和工具栏放入窗口
            self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=(0, 10))
            self.toolbar.pack(fill=tk.X, padx=5)
            
            plt.tight_layout()
            
        except Exception as e:
            # 显示错误信息
            error_frame = tk.Frame(parent, bg='#f0f2f5')
            error_frame.pack(fill=tk.BOTH, expand=True)
            
            error_label = tk.Label(error_frame, text=f"图表生成失败: {str(e)}", 
                                  bg='#f0f2f5', fg='red')
            error_label.pack(expand=True)

    def _center_chart_window(self):
        """图表窗口居中"""
        if self.chart_window:
            self.chart_window.update_idletasks()
            width = self.chart_window.winfo_width()
            height = self.chart_window.winfo_height()
            x = (self.chart_window.winfo_screenwidth() // 2) - (width // 2)
            y = (self.chart_window.winfo_screenheight() // 2) - (height // 2)
            self.chart_window.geometry(f'+{x}+{y}')

    def _on_chart_window_close(self):
        """关闭图表窗口"""
        if self.chart_window:
            # 清理matplotlib资源
            if hasattr(self, 'fig'):
                import matplotlib.pyplot as plt
                plt.close(self.fig)
            self.chart_window.destroy()
            self.chart_window = None


class MyActivitiesView(tk.Frame):
    """我的活动视图：展示居民已报名的活动，直接嵌入主窗口"""
    
    def __init__(self, parent, activity_controller, resident_info: dict, main_controller=None):
        super().__init__(parent)
        self.parent = parent
        self.activity_controller = activity_controller
        self.resident_info = resident_info
        self.main_controller = main_controller
        
        # 初始化筛选相关属性
        self._all_activities = []  # 保存所有活动数据
        self._current_filter_status = None  # 当前筛选状态
        self._selected_card_key = None  # 选中的卡片key
        
        # 初始化一个空的stats_cards字典，避免引用错误
        self.stats_cards = {}
        
        self.configure(bg='#f0f2f5')
        
        self._create_ui()
        self._load_activities()
        
        print(f"✅ [DEBUG] MyActivitiesView初始化成功 - {self.resident_info.get('name', '居民')}")
    
    def _create_ui(self):
        """创建用户界面"""
        # 创建主框架
        self.main_frame = tk.Frame(self, bg='#f0f2f5')
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # 功能按钮区域
        self._create_function_area()
        
        # 活动列表表格
        self._create_activities_table()
        
        # 状态栏
        self._create_status_bar()
    
    
    def _create_function_area(self):
        """创建功能按钮区域"""
        func_frame = tk.Frame(self.main_frame, bg='white', relief='raised', bd=1)
        func_frame.pack(fill=tk.X, pady=(0, 12))

        # 按钮容器
        btn_frame = tk.Frame(func_frame, bg='white')
        btn_frame.pack(fill=tk.X, padx=15, pady=15)
        
        # 定义按钮配置 - 添加状态筛选按钮
        button_configs = [
            ("🔍 查看详情", "#1890ff", self._view_activity_detail),
            ("❌ 取消报名", "#ff4d4f", self._cancel_signup),
            ("📊 报名统计", "#52c41a", self._show_signup_stats),
            ("🎯 状态筛选", "#fa8c16", self._open_status_filter),
            ("🔄 刷新列表", "#722ed1", self._load_activities)
        ]
        
        for i, (text, color, command) in enumerate(button_configs):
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
            
        
        # 配置列权重
        for i in range(len(button_configs)):
            btn_frame.columnconfigure(i, weight=1)
    
    def _create_activities_table(self):
        """创建活动列表表格"""
        # 表格标题栏
        table_header = tk.Frame(self.main_frame, bg='#f0f2f5')
        table_header.pack(fill=tk.X, pady=(0, 8))
        
        # 左侧标题
        title_label = tk.Label(table_header, text="📋 我的报名活动", 
                              font=('Microsoft YaHei', 12, 'bold'),
                              bg='#f0f2f5', fg='#262626')
        title_label.pack(side=tk.LEFT)
        
        # 右侧统计信息
        self.stats_label = tk.Label(table_header, text="加载中...",
                                   bg='#f0f2f5', fg='#595959',
                                   font=('Microsoft YaHei', 9))
        self.stats_label.pack(side=tk.RIGHT)
        
        # 表格容器
        self.table_frame = tk.Frame(self.main_frame, bg='white', relief='raised', bd=1)
        self.table_frame.pack(fill=tk.BOTH, expand=True)
        
        # 设置表格样式 - 与主界面保持一致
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
        self.activities_table = ttk.Treeview(
            self.table_frame,
            columns=('activity_no', 'name', 'activity_date', 'location', 'status', 'signup_time'),
            show='headings',
            style="Treeview",
            height=18  # 设置表格行数
        )
        
        # 配置列
        columns_config = [
            ('activity_no', '活动编号', 150, tk.CENTER),
            ('name', '活动名称', 200, tk.CENTER),
            ('activity_date', '活动时间', 180, tk.CENTER),
            ('location', '活动地点', 150, tk.CENTER),
            ('status', '活动状态', 120, tk.CENTER),
            ('signup_time', '报名时间', 180, tk.CENTER)
        ]
        
        for col, text, width, anchor in columns_config:
            self.activities_table.heading(col, text=text, anchor=anchor)
            self.activities_table.column(col, width=width, anchor=anchor, minwidth=width//2)
        
        # 添加滚动条
        self._add_scrollbars()
    
    def _add_scrollbars(self):
        """添加滚动条"""
        # 垂直滚动条
        v_scroll = ttk.Scrollbar(self.table_frame, orient='vertical',
                                command=self.activities_table.yview)
        self.activities_table.configure(yscrollcommand=v_scroll.set)
        
        # 水平滚动条
        h_scroll = ttk.Scrollbar(self.table_frame, orient='horizontal',
                                command=self.activities_table.xview)
        self.activities_table.configure(xscrollcommand=h_scroll.set)
        
        # 布局 - 与主界面保持一致
        self.activities_table.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew', columnspan=2)
        
        # 配置权重
        self.table_frame.grid_rowconfigure(0, weight=1)
        self.table_frame.grid_columnconfigure(0, weight=1)
    
    def _create_status_bar(self):
        """创建状态栏"""
        self.status_bar = tk.Label(self.main_frame, text="就绪",
                                  bg='#f0f2f5', fg='#595959',
                                  font=('Microsoft YaHei', 8),
                                  relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(fill=tk.X, pady=(8, 0))
    
    def _bind_mouse_wheel(self):
        """绑定鼠标滚轮事件"""
        # 绑定到表格
        self.activities_table.bind("<MouseWheel>", self._on_mouse_wheel)
        self.activities_table.bind("<Button-4>", self._on_mouse_wheel)  # Linux向上滚动
        self.activities_table.bind("<Button-5>", self._on_mouse_wheel)  # Linux向下滚动
        
        # 绑定到整个框架
        self.bind("<MouseWheel>", self._on_window_mouse_wheel)
        self.bind("<Button-4>", self._on_window_mouse_wheel)
        self.bind("<Button-5>", self._on_window_mouse_wheel)
    
    def _on_mouse_wheel(self, event):
        """处理鼠标滚轮事件（表格内）"""
        if event.delta:
            # Windows/MacOS
            self.activities_table.yview_scroll(int(-1 * (event.delta / 120)), "units")
        else:
            # Linux
            if event.num == 4:
                self.activities_table.yview_scroll(-1, "units")
            elif event.num == 5:
                self.activities_table.yview_scroll(1, "units")
        return "break"
    
    def _on_window_mouse_wheel(self, event):
        """处理鼠标滚轮事件（窗口其他位置）"""
        # 检查鼠标位置是否在表格区域
        x, y = self.activities_table.winfo_rootx(), self.activities_table.winfo_rooty()
        width, height = self.activities_table.winfo_width(), self.activities_table.winfo_height()
        
        if x <= event.x_root <= x + width and y <= event.y_root <= y + height:
            # 鼠标在表格区域内，滚动表格
            if event.delta:
                self.activities_table.yview_scroll(int(-1 * (event.delta / 120)), "units")
            else:
                if event.num == 4:
                    self.activities_table.yview_scroll(-1, "units")
                elif event.num == 5:
                    self.activities_table.yview_scroll(1, "units")
    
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
            x = widget.winfo_rootx() + 25
            y = widget.winfo_rooty() + 25
            
            # 创建工具提示窗口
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
            
            # 延迟关闭
            tooltip.after(3000, hide_tooltip)
        
        def hide_tooltip():
            nonlocal tooltip
            if tooltip:
                tooltip.destroy()
                tooltip = None
        
        widget.bind("<Enter>", show_tooltip)
        widget.bind("<Leave>", lambda e: hide_tooltip())
    
    def _load_activities(self):
        """加载用户的报名活动"""
        try:
            self.status_bar.config(text="正在加载活动数据...")
            self.update()
            
            # 获取用户的活动
            activities = self.activity_controller.get_user_activities(
                self.resident_info.get('id_card', '')
            )
            
            # 保存所有活动数据
            self._all_activities = activities
            
            # 清空现有数据
            for item in self.activities_table.get_children():
                self.activities_table.delete(item)
            
            # 插入新数据
            for activity in activities:
                item_id = self.activities_table.insert(
                    "", tk.END,
                    values=(
                        activity.get("activity_no", ""),
                        activity.get("name", ""),
                        activity.get("activity_date", ""),
                        activity.get("location", ""),
                        activity.get("status_text", ""),
                        activity.get("signup_time", "未知")
                    )
                )
                
                # 根据状态设置行颜色 - 与主界面保持一致
                status = activity.get("status", 0)
                if status == 1:  # 报名中
                    self.activities_table.tag_configure('报名中', background="#eeffdc")
                    self.activities_table.item(item_id, tags=('报名中',))
                elif status == 2:  # 进行中
                    self.activities_table.tag_configure('进行中', background='#e6f7ff')
                    self.activities_table.item(item_id, tags=('进行中',))
                elif status == 3:  # 已结束
                    self.activities_table.tag_configure('已结束', background="#ffe7e7")
                    self.activities_table.item(item_id, tags=('已结束',))
                elif status == 4:  # 已取消
                    self.activities_table.tag_configure('已取消', background="#7d7171")
                    self.activities_table.item(item_id, tags=('已取消',))
            
            # 更新右上角统计信息
            total = len(activities)
            stats_text = f"总计: {total} 个活动"
            self.stats_label.config(text=stats_text)
            
            # 清除筛选状态
            if hasattr(self, '_current_filter_status'):
                delattr(self, '_current_filter_status')
            
            # 清除选中状态
            if hasattr(self, '_selected_card_key'):
                delattr(self, '_selected_card_key')
            
            # 更新状态栏
            if total > 0:
                # 统计各种状态的数量
                status_counts = {'报名中': 0, '进行中': 0, '已结束': 0, '已取消': 0}
                for activity in activities:
                    status_text = activity.get("status_text", "")
                    if status_text in status_counts:
                        status_counts[status_text] += 1
                
                # 创建状态摘要
                summary_parts = []
                for status_text, count in status_counts.items():
                    if count > 0:
                        summary_parts.append(f"{status_text}: {count}")
                
                status_summary = " | ".join(summary_parts)
                self.status_bar.config(text=f"成功加载 {total} 个活动，{status_summary}")
            else:
                self.status_bar.config(text="您还没有报名任何活动")
            
        except Exception as e:
            self.status_bar.config(text=f"加载失败: {str(e)}")
            self._show_error_dialog("加载失败", f"加载活动数据失败: {str(e)}")
    
    def _load_activities_into_table(self, activities):
        """将活动数据加载到表格中"""
        print(f"🔄 [DEBUG] _load_activities_into_table 开始，活动数量: {len(activities)}")
        
        # 清空现有数据
        for item in self.activities_table.get_children():
            self.activities_table.delete(item)
        
        # 首先配置所有可能的标签
        self.activities_table.tag_configure('报名中', background="#eeffdc")
        self.activities_table.tag_configure('进行中', background='#e6f7ff')
        self.activities_table.tag_configure('已结束', background="#ffe7e7")
        self.activities_table.tag_configure('已取消', background="#7d7171")
        
        # 插入新数据
        for activity in activities:
            try:
                item_id = self.activities_table.insert(
                    "", tk.END,
                    values=(
                        activity.get("activity_no", ""),
                        activity.get("name", ""),
                        activity.get("activity_date", ""),
                        activity.get("location", ""),
                        activity.get("status_text", ""),
                        activity.get("signup_time", "未知")
                    )
                )
                
                # 根据状态设置行颜色
                status_text = activity.get("status_text", "")
                if status_text in ["报名中", "进行中", "已结束", "已取消"]:
                    self.activities_table.item(item_id, tags=(status_text,))
            except Exception as e:
                print(f"⚠️ [DEBUG] 插入活动数据失败: {e}")
                continue
        
        print(f"✅ [DEBUG] _load_activities_into_table 完成")

    def _view_activity_detail(self):
        """查看活动详情"""
        selected_items = self.activities_table.selection()
        if not selected_items:
            self._show_warning_dialog("操作提示", "请先选择要查看的活动")
            return
        
        # 获取选中活动的编号
        selected_activity_no = self.activities_table.item(selected_items[0])["values"][0]
        
        # 调用控制器查看详情
        if hasattr(self.activity_controller, 'view_activity_details'):
            self.activity_controller.view_activity_details(selected_activity_no)
        else:
            self._show_info_dialog("活动详情", 
                                 f"活动编号: {selected_activity_no}\n"
                                 f"活动名称: {self.activities_table.item(selected_items[0])['values'][1]}")
    
    def _cancel_signup(self):
        """取消活动报名"""
        selected_items = self.activities_table.selection()
        if not selected_items:
            self._show_warning_dialog("操作提示", "请先选择要取消报名的活动")
            return
        
        # 获取选中活动信息
        selected_item = self.activities_table.item(selected_items[0])
        activity_no = selected_item["values"][0]
        activity_name = selected_item["values"][1]
        activity_status = selected_item["values"][4]
        
        # 检查活动状态
        if activity_status != "报名中":
            self._show_warning_dialog("报名失败", "只有'报名中'状态的活动可以取消报名")
            return
        
        # 显示确认对话框
        if messagebox.askyesno("确认取消报名", 
                              f"确定要取消报名以下活动吗？\n\n活动名称：{activity_name}\n活动编号：{activity_no}"):
            self._perform_cancel_signup(activity_no, activity_name)
    
    def _perform_cancel_signup(self, activity_no: str, activity_name: str):
        """执行取消报名操作"""
        try:
            success, message = self.activity_controller.cancel_activity_signup(
                self.resident_info.get('id_card', ''),
                activity_no
            )
            
            if success:
                self._show_success_dialog("取消成功", message)
                # 刷新列表
                self._load_activities()
            else:
                self._show_error_dialog("取消失败", message)
                
        except Exception as e:
            self._show_error_dialog("取消失败", f"取消报名时出错: {str(e)}")

    def _open_status_filter(self):
        """打开状态筛选对话框"""
        # 创建筛选对话框
        filter_dialog = tk.Toplevel(self)
        filter_dialog.title("活动状态筛选")
        filter_dialog.geometry("600x500")
        filter_dialog.configure(bg='#f0f2f5')
        filter_dialog.resizable(False, False)
        
        # 居中显示
        filter_dialog.transient(self)
        filter_dialog.grab_set()
        
        # 标题
        title_frame = tk.Frame(filter_dialog, bg='#2c3e50')
        title_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(title_frame, text="🎯 状态筛选", 
                font=('Microsoft YaHei', 14, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=12)
        
        # 说明文字
        info_frame = tk.Frame(filter_dialog, bg='#f0f2f5', padx=20, pady=10)
        info_frame.pack(fill='x')
        
        tk.Label(info_frame, text="请选择要筛选的活动状态：", 
                font=('Microsoft YaHei', 11),
                bg='#f0f2f5', fg='#262626').pack(anchor='w')
        
        # 状态选择区域
        status_frame = tk.Frame(filter_dialog, bg='white', relief='solid', bd=1)
        status_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # 状态选项
        status_options = [
            ("📝", "报名中", "#e8fbdf"),
            ("🎯", "进行中", "#e9f5ff"),
            ("✅", "已结束", "#f4ecff"),
            ("❌", "已取消", "#ffe2e2"),
            ("📋", "全部", "#CECECE")
        ]

        
        # 创建单选按钮
        self.filter_status_var = tk.StringVar(value="全部")
        
        for i, (icon, text, color) in enumerate(status_options):
            option_frame = tk.Frame(status_frame, bg='white')
            option_frame.pack(fill='x', padx=15, pady=8)
            
            # 创建单选按钮
            rb = tk.Radiobutton(
                option_frame,
                text=f"{icon} {text}",
                variable=self.filter_status_var,
                value=text,
                bg='white',
                fg='#262626',
                font=('Microsoft YaHei', 10),
                selectcolor='white',
                indicatoron=1,
                cursor='hand2'
            )
            rb.pack(anchor='w')
            
            # 设置单选按钮颜色
            rb.config(selectcolor=color, activebackground='#f0f2f5')
            
            # 绑定悬停效果
            def make_hover_enter(rb_obj=rb, color=color):
                return lambda e: rb_obj.config(bg='#f5f5f5', activebackground='#f5f5f5')
            
            def make_hover_leave(rb_obj=rb):
                return lambda e: rb_obj.config(bg='white', activebackground='white')
            
            rb.bind("<Enter>", make_hover_enter())
            rb.bind("<Leave>", make_hover_leave())
        
        # 按钮区域
        button_frame = tk.Frame(filter_dialog, bg='#f0f2f5', padx=20, pady=10)
        button_frame.pack(fill='x')
        
        # 筛选按钮
        filter_btn = tk.Button(button_frame, text="应用筛选", 
                              bg='#1890ff', fg='white',
                              font=('Microsoft YaHei', 10, 'bold'),
                              relief='raised', bd=2,
                              cursor='hand2',
                              command=lambda: self._apply_status_filter(filter_dialog),
                              width=15)
        filter_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # 取消按钮
        cancel_btn = tk.Button(button_frame, text="取消", 
                              bg='white', fg='#595959',
                              font=('Microsoft YaHei', 10),
                              relief='raised', bd=1,
                              command=filter_dialog.destroy,
                              width=15)
        cancel_btn.pack(side=tk.RIGHT)
        
        # 绑定悬停效果
        def on_filter_enter(e):
            filter_btn.config(bg='#40a9ff')
        
        def on_filter_leave(e):
            filter_btn.config(bg='#1890ff')
        
        def on_cancel_enter(e):
            cancel_btn.config(bg='#f5f5f5')
        
        def on_cancel_leave(e):
            cancel_btn.config(bg='white')
        
        filter_btn.bind("<Enter>", on_filter_enter)
        filter_btn.bind("<Leave>", on_filter_leave)
        cancel_btn.bind("<Enter>", on_cancel_enter)
        cancel_btn.bind("<Leave>", on_cancel_leave)
        
        # 绑定回车键
        filter_dialog.bind('<Return>', lambda e: self._apply_status_filter(filter_dialog))
        
        # 窗口居中
        self._center_window(filter_dialog)

    def _reset_filter(self):
        """重置筛选，显示所有活动"""
        if hasattr(self, '_all_activities') and self._all_activities:
            # 加载所有活动
            self._load_activities_into_table(self._all_activities)
            
            # 更新统计信息
            total = len(self._all_activities)
            self.stats_label.config(text=f"总计: {total} 个活动")
            self.status_bar.config(text="已显示所有活动")
            
            # 清除筛选状态
            if hasattr(self, '_current_filter_status'):
                delattr(self, '_current_filter_status')
            
            # 清除选中状态
            if hasattr(self, '_selected_card_key'):
                delattr(self, '_selected_card_key')

    def _apply_status_filter(self, dialog):
        """应用状态筛选"""
        selected_status = self.filter_status_var.get()
        
        print(f"🎯 [DEBUG] 选择的筛选状态: {selected_status}")
        
        # 关闭对话框
        dialog.destroy()
        
        # 根据选择调用不同的筛选方法
        if selected_status == "全部":
            print("🔄 [DEBUG] 重置筛选")
            self._reset_filter()
            self.status_bar.config(text="已显示所有活动")
        else:
            print(f"🔍 [DEBUG] 开始筛选: {selected_status}")
            # 直接调用筛选方法
            self._filter_by_status(selected_status)

    def _filter_by_status(self, status_text, card_key=None):
        """按状态筛选活动 - 可以被外部调用"""
        try:
            print(f"🔍 [DEBUG] _filter_by_status 开始，状态: {status_text}")
            
            # 确保有所有活动数据
            if not hasattr(self, '_all_activities') or not self._all_activities:
                print("⚠️ [DEBUG] 没有活动数据")
                messagebox.showinfo("提示", "暂无活动数据")
                return
            
            # 检查是否有当前筛选状态，如果是相同状态则重置
            if hasattr(self, '_current_filter_status') and self._current_filter_status == status_text:
                print(f"🔄 [DEBUG] 相同状态，重置筛选: {status_text}")
                self._reset_filter()
                return
            
            # 保存当前筛选状态
            self._current_filter_status = status_text
            print(f"📝 [DEBUG] 保存筛选状态: {status_text}")
            
            # 筛选活动
            filtered_activities = []
            for activity in self._all_activities:
                if activity.get("status_text", "") == status_text:
                    filtered_activities.append(activity)
            
            print(f"📊 [DEBUG] 筛选结果: 找到 {len(filtered_activities)} 个{status_text}活动")
            
            # 检查是否有数据
            if not filtered_activities:
                print("⚠️ [DEBUG] 没有找到符合条件的活动")
                messagebox.showinfo("筛选结果", f"没有找到{status_text}状态的活动")
                self._reset_filter()
                return
            
            # 加载筛选后的活动到表格
            print("🔄 [DEBUG] 正在加载筛选后的活动到表格...")
            self._load_activities_into_table(filtered_activities)
            
            # 更新统计信息
            total = len(filtered_activities)
            self.stats_label.config(text=f"筛选: {status_text} ({total}个活动)")
            self.status_bar.config(text=f"已筛选显示 {total} 个{status_text}活动，点击'刷新列表'可取消筛选")
            
            print(f"✅ [DEBUG] 筛选完成，显示 {total} 个{status_text}活动")
            
        except Exception as e:
            print(f"❌ [DEBUG] 筛选失败: {e}")
            import traceback
            traceback.print_exc()
            self._show_error_dialog("筛选失败", f"按状态筛选活动失败: {str(e)}")
    
    def _center_window(self, window):
        """窗口居中显示"""
        window.update_idletasks()
        width = window.winfo_width()
        height = window.winfo_height()
        x = (window.winfo_screenwidth() // 2) - (width // 2)
        y = (window.winfo_screenheight() // 2) - (height // 2)
        window.geometry(f'+{x}+{y}')


    
    def _show_signup_stats(self):
        """显示报名统计图表"""
        try:
            # 获取活动数据
            activities = self.activity_controller.get_user_activities(
                self.resident_info.get('id_card', '')
            )
            
            if not activities:
                messagebox.showinfo("统计提示", "您还没有报名任何活动，无法生成统计图表")
                return
            
            # 创建统计图表窗口
            self._create_stats_chart(activities)
            
        except Exception as e:
            self._show_error_dialog("统计失败", f"生成统计图表失败: {str(e)}")

    def _create_stats_chart(self, activities):
        """创建统计图表"""
        try:
            # 创建图表窗口
            chart_window = tk.Toplevel(self)
            chart_window.title("我的活动统计图表")
            chart_window.geometry("900x600")
            chart_window.configure(bg='#f0f2f5')
            
            # 标题
            title_frame = tk.Frame(chart_window, bg='#2c3e50')
            title_frame.pack(fill='x', pady=(0, 15))
            
            tk.Label(title_frame, text="📊 我的活动统计图表", 
                    font=('Microsoft YaHei', 16, 'bold'),
                    bg='#2c3e50', fg='white').pack(pady=12)
            
            # 主框架
            main_frame = tk.Frame(chart_window, bg='#f0f2f5')
            main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
            
            # 创建Matplotlib图表
            self._create_matplotlib_chart(main_frame, activities)
            
            # 关闭按钮
            close_frame = tk.Frame(main_frame, bg='#f0f2f5')
            close_frame.pack(pady=10)
            
            close_btn = tk.Button(close_frame, text="关闭", 
                                 bg='#1890ff', fg='white',
                                 font=('Microsoft YaHei', 10, 'bold'),
                                 relief='raised', bd=2,
                                 cursor='hand2',
                                 command=chart_window.destroy,
                                 width=20)
            close_btn.pack()
            
            def on_close_enter(e):
                close_btn.config(bg='#40a9ff')
            
            def on_close_leave(e):
                close_btn.config(bg='#1890ff')
            
            close_btn.bind("<Enter>", on_close_enter)
            close_btn.bind("<Leave>", on_close_leave)
            
        except Exception as e:
            self._show_error_dialog("图表错误", f"创建统计图表失败: {str(e)}")
    
    def _create_matplotlib_chart(self, parent, activities):
        """创建Matplotlib图表"""
        try:
            import matplotlib.pyplot as plt
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
            
            # 设置中文字体
            plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
            plt.rcParams['axes.unicode_minus'] = False
            
            # 创建图形和子图
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6), dpi=100)
            fig.suptitle(f"我的活动统计 - {self.resident_info.get('name', '居民')}", fontsize=14, fontweight='bold')
            
            # 1. 状态分布饼图
            status_counts = {'报名中': 0, '进行中': 0, '已结束': 0, '已取消': 0}
            for activity in activities:
                status_text = activity.get("status_text", "")
                if status_text in status_counts:
                    status_counts[status_text] += 1
            
            # 过滤掉数量为0的状态
            labels = []
            sizes = []
            colors = []
            color_map = {
                '报名中': '#52c41a',
                '进行中': '#1890ff',
                '已结束': '#722ed1',
                '已取消': '#ff4d4f'
            }
            
            for status_text, count in status_counts.items():
                if count > 0:
                    labels.append(status_text)
                    sizes.append(count)
                    colors.append(color_map.get(status_text, '#999999'))
            
            if sizes:
                ax1.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
                ax1.set_title('活动状态分布')
                ax1.axis('equal')
            else:
                ax1.text(0.5, 0.5, "暂无数据", ha="center", va="center", fontsize=12)
                ax1.set_title('活动状态分布')
            
            # 2. 月度活动数量柱状图
            # 统计每个月的活动数量
            monthly_counts = {}
            for activity in activities:
                try:
                    date_str = activity.get("activity_date", "")
                    if " " in date_str:
                        date_part = date_str.split(" ")[0]
                    else:
                        date_part = date_str
                    
                    # 提取年月
                    if len(date_part) >= 7:
                        year_month = date_part[:7]  # YYYY-MM
                        monthly_counts[year_month] = monthly_counts.get(year_month, 0) + 1
                except:
                    continue
            
            if monthly_counts:
                months = list(monthly_counts.keys())
                counts = list(monthly_counts.values())
                
                # 按年月排序
                sorted_items = sorted(zip(months, counts))
                months = [item[0] for item in sorted_items]
                counts = [item[1] for item in sorted_items]
                
                bars = ax2.bar(months, counts, color='#1890ff', alpha=0.7)
                ax2.set_title('月度活动数量')
                ax2.set_xlabel('年月')
                ax2.set_ylabel('活动数量')
                ax2.tick_params(axis='x', rotation=45)
                
                # 添加数值标签
                for bar, count in zip(bars, counts):
                    height = bar.get_height()
                    ax2.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                           f'{count}', ha='center', va='bottom', fontsize=9)
                
                ax2.grid(True, alpha=0.3, linestyle='--', axis='y')
            else:
                ax2.text(0.5, 0.5, "暂无数据", ha="center", va="center", fontsize=12)
                ax2.set_title('月度活动数量')
            
            plt.tight_layout()
            
            # 创建画布
            canvas = FigureCanvasTkAgg(fig, master=parent)
            canvas.draw()
            
            # 添加导航工具栏
            toolbar = NavigationToolbar2Tk(canvas, parent)
            toolbar.update()
            
            # 将画布和工具栏放入窗口
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=(0, 10))
            toolbar.pack(fill=tk.X, padx=5)
            
        except Exception as e:
            # 显示错误信息
            error_frame = tk.Frame(parent, bg='#f0f2f5')
            error_frame.pack(fill=tk.BOTH, expand=True)
            
            error_label = tk.Label(error_frame, text=f"图表生成失败: {str(e)}", 
                                  bg='#f0f2f5', fg='red')
            error_label.pack(expand=True)
    
    def _return_to_home(self):
        """返回首页"""
        if self.main_controller:
            self.main_controller._show_home_page()
    
    def reset_filter(self):
        """重置筛选，显示所有活动"""
        if hasattr(self, '_all_activities'):
            self._load_activities()
            self.stats_label.config(text="总计")
            self.status_bar.config(text="已显示所有活动")
            
            # 重置卡片样式
            for card_key, card_info in self.stats_cards.items():
                original_bg = card_info['bg_color']
                card_info['frame'].config(bg=original_bg, relief='raised', bd=1)
                
                # 恢复卡片内背景色
                for widget in card_info['frame'].winfo_children():
                    if isinstance(widget, tk.Frame):
                        widget.config(bg=original_bg)
                        for child in widget.winfo_children():
                            if isinstance(child, (tk.Label, tk.Frame)):
                                child.config(bg=original_bg, fg=card_info['color'])

    def _show_warning_dialog(self, title, message):
        """显示警告对话框"""
        messagebox.showwarning(title, message)
    
    def _show_error_dialog(self, title, message):
        """显示错误对话框"""
        messagebox.showerror(title, message)
    
    def _show_success_dialog(self, title, message):
        """显示成功对话框"""
        messagebox.showinfo(title, message)
    
    def _show_info_dialog(self, title, message):
        """显示信息对话框"""
        messagebox.showinfo(title, message)
    
    def refresh(self):
        """供外部调用的刷新接口"""
        self._load_activities()
    
    def pack(self, **kwargs):
        """显示视图"""
        kwargs['fill'] = 'both'
        kwargs['expand'] = True
        super().pack(**kwargs)
        print("✅ 我的活动视图显示")
    
    def pack_forget(self):
        """隐藏视图"""
        super().pack_forget()
        print("✅ 我的活动视图隐藏")