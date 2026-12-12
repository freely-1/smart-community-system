import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, project_root)
import tkinter as tk
from tkinter import messagebox
from typing import Dict
from src.view.repair_view import RepairMainView
from src.core.repair_management.repair_model import Repair
from src.core.repair_management.repair_crud import (
    add_repair, get_repair_by_no, get_repairs_by_id_card, get_repairs_by_status,
    update_repair_status as db_update_status
)
from src.core.resident_management.db_crud import get_resident_by_id_card

class RepairController:
    def __init__(self, root, main_controller=None):
        self.root = root
        self.main_controller = main_controller
        self.view = RepairMainView(root)
        self.view.set_controller(self)
        self.current_resident_id_card = None
        self.current_resident_info = None
        
        self.refresh_table()
    
    def set_resident_mode(self, resident_info):
        """设置为居民模式"""
        self.current_resident_info = resident_info
        self.current_resident_id_card = resident_info.get('id_card')
        
        # 更新视图为居民模式
        self.view.set_resident_mode(resident_info)
    
    def show_resident_repairs(self, resident_id_card):
        """显示特定居民的报修记录"""
        self.current_resident_id_card = resident_id_card
        self.refresh_table_for_resident(resident_id_card)
    
    def refresh_table_for_resident(self, resident_id_card):
        """刷新指定居民的报修表格"""
        try:
            from src.core.repair_management.repair_crud import DBConnection
            from datetime import datetime
            
            # 查询指定居民的报修记录
            sql = "SELECT * FROM repair WHERE id_card = ? ORDER BY create_time DESC;"
            with DBConnection() as db:
                cursor = db.execute(sql, (resident_id_card,))
                rows = cursor.fetchall()
                repairs = [Repair(
                    repair_no=row["repair_no"],
                    id_card=row["id_card"],
                    content=row["content"],
                    status=row["status"],
                    create_time=datetime.strptime(row["create_time"], "%Y-%m-%d %H:%M:%S")
                ) for row in rows]
            
            # 获取居民信息
            resident = get_resident_by_id_card(resident_id_card)
            resident_name = resident.name if resident else "未知居民"
            
            # 格式化数据
            repair_list = []
            for repair in repairs:
                repair_list.append(self._format_repair_for_table(repair, resident_name))
            
            # 更新表格
            self.view.update_table(repair_list)
            
        except Exception as e:
            messagebox.showerror("操作失败", f"加载我的报修失败: {str(e)}")
    
    def handle_add_repair(self, id_card: str, content: str):
        """处理新增报修"""
        try:
            # 检查权限：居民只能为自己创建报修
            if self.current_resident_id_card and id_card != self.current_resident_id_card:
                messagebox.showerror("权限不足", "您只能为自己创建报修")
                return
            
            # 验证内容
            if not content or len(content.strip()) == 0:
                messagebox.showerror("输入错误", "报修内容不能为空")
                return
            
            if len(content.strip()) > 200:
                messagebox.showerror("输入错误", "报修内容不能超过200字")
                return
            
            repair = Repair(id_card=id_card, content=content.strip())
            add_repair(repair)
            messagebox.showinfo("操作成功", f"报修单{repair.repair_no}新增成功")
            
            # 刷新表格
            if self.current_resident_id_card:
                self.refresh_table_for_resident(self.current_resident_id_card)
            else:
                self.refresh_table()
                
        except Exception as e:
            messagebox.showerror("操作失败", f"新增报修单失败: {str(e)}")

    def handle_resident_add_repair(self, content: str):
        """居民新增报修的简化方法"""
        if not self.current_resident_id_card:
            messagebox.showerror("错误", "未获取到居民信息")
            return
        
        self.handle_add_repair(self.current_resident_id_card, content)

    def open_simple_add_repair_form(self):
        """打开简化版的新增报修表单"""
        if not self.current_resident_info:
            messagebox.showerror("错误", "未获取到居民信息")
            return
        
        # 创建简化表单
        form = SimpleAddRepairForm(self.root, self.current_resident_info)
        form.set_confirm_callback(self.handle_resident_add_repair)
    
    def handle_update_status(self, repair_no: str, new_status: str):
        """处理状态更新"""
        try:
            # 检查权限：居民只能更新自己的报修
            if self.current_resident_id_card:
                repair = get_repair_by_no(repair_no)
                if repair and repair.id_card != self.current_resident_id_card:
                    messagebox.showerror("权限不足", "您只能更新自己的报修")
                    return
            
            success = db_update_status(repair_no, new_status)
            if success:
                messagebox.showinfo("操作成功", f"报修单{repair_no}状态更新为{new_status}")
                if self.current_resident_id_card:
                    self.refresh_table_for_resident(self.current_resident_id_card)
                else:
                    self.refresh_table()
        except Exception as e:
            messagebox.showerror("操作失败", f"更新状态失败: {str(e)}")
    
    def handle_query_repair(self, query_type: str, query_condition: str):
        """处理查询"""
        try:
            # 如果当前是居民视图，限制查询
            if self.current_resident_id_card:
                if query_type == "id_card" and query_condition != self.current_resident_id_card:
                    messagebox.showwarning("权限提示", "您只能查询自己的报修记录")
                    return
            
            if query_type == "id_card":
                repairs = get_repairs_by_id_card(query_condition)
                resident = get_resident_by_id_card(query_condition)
                resident_name = resident.name if resident else "未知居民"
                repair_list = [self._format_repair_for_table(repair, resident_name) for repair in repairs]
            else:
                repairs = get_repairs_by_status(query_condition)
                repair_list = []
                for repair in repairs:
                    # 如果是居民视图，只显示自己的记录
                    if self.current_resident_id_card and repair.id_card != self.current_resident_id_card:
                        continue
                    
                    resident = get_resident_by_id_card(repair.id_card)
                    resident_name = resident.name if resident else "未知居民"
                    repair_list.append(self._format_repair_for_table(repair, resident_name))
            
            self.view.update_table(repair_list)
            if not repair_list:
                messagebox.showwarning("查询结果", f"未找到符合条件的报修单")
        except Exception as e:
            messagebox.showerror("操作失败", f"查询报修单失败: {str(e)}")
    
    def refresh_table(self):
        """刷新所有报修表格"""
        try:
            from src.core.repair_management.repair_crud import DBConnection
            from datetime import datetime
            
            sql = "SELECT * FROM repair ORDER BY create_time DESC;"
            with DBConnection() as db:
                cursor = db.execute(sql)
                rows = cursor.fetchall()
                repairs = [Repair(
                    repair_no=row["repair_no"],
                    id_card=row["id_card"],
                    content=row["content"],
                    status=row["status"],
                    create_time=datetime.strptime(row["create_time"], "%Y-%m-%d %H:%M:%S")
                ) for row in rows]
            
            repair_list = []
            for repair in repairs:
                resident = get_resident_by_id_card(repair.id_card)
                resident_name = resident.name if resident else "未知居民"
                repair_list.append(self._format_repair_for_table(repair, resident_name))
            
            self.view.update_table(repair_list)
            
            # 重置为普通管理员视图
            if hasattr(self.view, 'add_btn'):
                self.view.add_btn.config(state='normal', text="➕ 新增报修")
                
        except Exception as e:
            messagebox.showerror("操作失败", f"刷新报修单表格失败: {str(e)}")
    
    def _format_repair_for_table(self, repair: Repair, resident_name: str) -> Dict[str, str]:
        """格式化报修数据用于表格显示"""
        return {
            "repair_no": repair.repair_no,
            "name": resident_name,
            "id_card": repair.id_card,
            "content": repair.content,
            "status": repair.status,
            "create_time": repair.create_time.strftime("%Y-%m-%d %H:%M:%S")
        }
    
    def get_current_resident_id_card(self):
        """获取当前居民身份证号"""
        return self.current_resident_id_card
    
class SimpleAddRepairForm(tk.Toplevel):
    """简化版新增报修表单 - 只输入内容"""
    
    def __init__(self, parent, resident_info):
        super().__init__(parent)
        self.title("新增报修")
        self.geometry("500x400")
        self.configure(bg='#f0f2f5')
        self.transient(parent)
        self.grab_set()
        self.resizable(False, False)
        
        # 标题区域
        title_frame = tk.Frame(self, bg='#2c3e50')
        title_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(title_frame, text="➕ 新增报修", 
                font=('Microsoft YaHei', 16, 'bold'),
                bg='#2c3e50', fg='white').pack(pady=12)
        
        # 居民信息显示
        info_frame = tk.Frame(self, bg='#f0f2f5', relief='solid', bd=1)
        info_frame.pack(fill='x', padx=20, pady=(0, 15))
        
        tk.Label(info_frame, text=f"👤 居民：{resident_info.get('name', '')}", 
                font=('Microsoft YaHei', 10),
                bg='white', fg='#262626').pack(anchor='w', padx=10, pady=8)
        
        tk.Label(info_frame, text=f"🆔 身份证号：{resident_info.get('id_card', '')}", 
                font=('Microsoft YaHei', 9),
                bg='white', fg='#666666').pack(anchor='w', padx=10, pady=(0, 8))
        
        tk.Label(info_frame, text=f"🏠 住址：{resident_info.get('address', '')}", 
                font=('Microsoft YaHei', 9),
                bg='white', fg='#666666').pack(anchor='w', padx=10, pady=(0, 8))
        
        # 表单容器
        self.form_frame = tk.Frame(self, bg='#f0f2f5')
        self.form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # 报修内容
        tk.Label(self.form_frame, text="📝 报修内容*（≤200字）:", 
                bg='#f0f2f5', fg='#262626',
                font=('Microsoft YaHei', 11)).pack(anchor='w', pady=(0, 8))
        
        self.content_text = tk.Text(self.form_frame, width=50, height=8, wrap=tk.WORD,
                                   font=('Microsoft YaHei', 10),
                                   relief='solid', bd=1)
        self.content_text.pack(pady=(0, 10))
        self.content_text.focus_set()
        
        # 字数统计
        self.word_count_label = tk.Label(self.form_frame, text="当前字数: 0/200",
                                        bg='#f0f2f5', fg='#666666',
                                        font=('Microsoft YaHei', 8))
        self.word_count_label.pack(anchor='e')
        
        # 绑定文本变化事件
        self.content_text.bind("<KeyRelease>", self._update_word_count)
        
        # 操作按钮
        btn_container = tk.Frame(self.form_frame, bg='#f0f2f5')
        btn_container.pack(pady=20)
        
        # 确认按钮
        self.confirm_btn = tk.Button(btn_container, text="提交报修", 
                                    bg='#1890ff', fg='white',
                                    font=('Microsoft YaHei', 10, 'bold'),
                                    relief='raised', bd=2,
                                    cursor='hand2',
                                    command=self._confirm,
                                    width=15, height=2)
        self.confirm_btn.pack(side=tk.LEFT, padx=15)
        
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
                                   command=self.destroy,
                                   width=15, height=2)
        self.cancel_btn.pack(side=tk.LEFT, padx=15)
        
        def on_cancel_enter(e):
            self.cancel_btn.config(bg='#f5f5f5')
        
        def on_cancel_leave(e):
            self.cancel_btn.config(bg='white')
        
        self.cancel_btn.bind("<Enter>", on_cancel_enter)
        self.cancel_btn.bind("<Leave>", on_cancel_leave)
        
        # 绑定回车键
        self.bind('<Return>', lambda e: self._confirm())
        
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
    
    def _update_word_count(self, event):
        """更新字数统计"""
        content = self.content_text.get("1.0", "end-1c")
        word_count = len(content.strip())
        self.word_count_label.config(text=f"当前字数: {word_count}/200")
        
        if word_count > 200:
            self.word_count_label.config(fg='red')
        else:
            self.word_count_label.config(fg='#666666')
    
    def set_confirm_callback(self, callback):
        """设置确认回调"""
        self.confirm_callback = callback
    
    def _confirm(self):
        """确认提交"""
        content = self.content_text.get("1.0", "end-1c").strip()
        
        if not content:
            messagebox.showwarning("输入错误", "请输入报修内容")
            return
        
        if len(content) > 200:
            messagebox.showwarning("输入错误", "报修内容不能超过200字")
            return
        
        if self.confirm_callback:
            try:
                self.confirm_callback(content)
                self.destroy()
            except Exception as e:
                messagebox.showerror("提交失败", f"提交报修失败: {str(e)}")