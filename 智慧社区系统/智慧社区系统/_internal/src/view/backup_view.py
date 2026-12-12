# src/view/backup_view.py
import tkinter as tk
from tkinter import ttk, messagebox, Listbox, END
import sys
import os

# 添加项目根目录到路径
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, project_root)

from src.core.utils.data_backup import DataBackup

class BackupView(tk.Toplevel):
    """数据备份与恢复 - 仅管理员可见"""
    def __init__(self, parent: tk.Tk, user_role=None):
        super().__init__(parent)
        
        # 权限检查
        if user_role and user_role != "admin":
            messagebox.showwarning("权限不足", "仅管理员可以使用数据备份功能")
            self.destroy()
            return
        
        # 获取正确的数据库路径
        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        db_path = os.path.join(current_dir, "data", "smart_community.db")
        # 初始化备份工具，传入正确的路径
        self.backup_tool = DataBackup(db_path)

        self.title("数据备份与恢复 (仅管理员可用)")
        self.geometry("600x400")
        self.transient(parent)  # 依附主窗口
        self.grab_set()  # 锁定焦点
        
        # 初始化备份工具
        self.backup_tool = DataBackup()
        
        # 1. 操作按钮区
        self.btn_frame = ttk.Frame(self, padding=(10, 5))
        self.btn_frame.pack(fill=tk.X, side=tk.TOP)

        self.backup_btn = ttk.Button(self.btn_frame, text="立即备份", command=self._do_backup)
        self.backup_btn.grid(row=0, column=0, padx=10, pady=5)

        self.restore_btn = ttk.Button(self.btn_frame, text="恢复数据", command=self._do_restore)
        self.restore_btn.grid(row=0, column=1, padx=10, pady=5)

        self.delete_btn = ttk.Button(self.btn_frame, text="删除备份", 
                                   command=self._do_delete, state=tk.DISABLED)
        self.delete_btn.grid(row=0, column=2, padx=10, pady=5)
        
        # 2. 备份列表区
        self.list_frame = ttk.Frame(self, padding=(10, 5))
        self.list_frame.pack(fill=tk.BOTH, expand=True, side=tk.TOP)
        
        ttk.Label(self.list_frame, text="备份文件列表 (最新备份在前，点击选中):").pack(anchor=tk.W)
        
        # 列表框
        self.backup_list = Listbox(self.list_frame, width=80, height=15, selectbackground="#4a86e8")
        self.backup_list.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        self.backup_list.bind('<<ListboxSelect>>', self._on_select)

        # 滚动条
        self.scrollbar = ttk.Scrollbar(self.list_frame, orient=tk.VERTICAL, command=self.backup_list.yview)
        self.scrollbar.pack(fill=tk.Y, side=tk.RIGHT)
        self.backup_list.config(yscrollcommand=self.scrollbar.set)
        
        # 加载备份列表
        self._load_backup_list()
    
    def _load_backup_list(self):
        """加载备份文件列表到列表框"""
        self.backup_list.delete(0, END)
        backups = self.backup_tool.list_backups()
        if not backups:
            self.backup_list.insert(END, "暂无备份文件 (请点击'立即备份'创建)")
            self.restore_btn.config(state=tk.DISABLED)
            return
        
        self.restore_btn.config(state=tk.NORMAL)
        for backup in backups:
            filename = backup.split("/")[-1]
            
            # 尝试解析两种格式的文件名
            if "smart_community_" in filename and ".db" in filename:
                # 提取时间部分：smart_community_20241221_153045.db → 20241221_153045
                time_str = filename.replace("smart_community_", "").replace(".db", "")
                
                # 格式1: 20241221_153045 (带有下划线)
                if "_" in time_str:
                    date_part = time_str.split("_")[0]
                    time_part = time_str.split("_")[1]
                    if len(date_part) == 8 and len(time_part) == 6:
                        # 格式化为可读时间
                        time_display = f'{date_part[:4]}-{date_part[4:6]}-{date_part[6:8]} {time_part[:2]}:{time_part[2:4]}:{time_part[4:6]}'
                        display_text = f"{filename} | 创建时间: {time_display}"
                    else:
                        time_display = time_str
                        display_text = f"{filename} | 时间: {time_display}"
                
                # 格式2: 20241221153045 (没有下划线)
                elif len(time_str) == 14:
                    time_display = f'{time_str[:4]}-{time_str[4:6]}-{time_str[6:8]} {time_str[8:10]}:{time_str[10:12]}:{time_str[12:14]}'
                    display_text = f"{filename} | 创建时间: {time_display}"
                
                else:
                    time_display = time_str
                    display_text = f"{filename} | 时间: {time_display}"
                
                self.backup_list.insert(END, display_text)
            
            # 兼容旧的community_格式
            elif "community_" in filename and ".db" in filename:
                time_str = filename.replace("community_", "").replace(".db", "")
                if len(time_str) == 14:
                    time_display = f'{time_str[:4]}-{time_str[4:6]}-{time_str[6:8]} {time_str[8:10]}:{time_str[10:12]}:{time_str[12:14]}'
                else:
                    time_display = time_str
                self.backup_list.insert(END, f"{filename} | 创建时间: {time_display}")
            
            # 其他格式的文件
            else:
                self.backup_list.insert(END, filename)
    
    def _on_select(self, event):
        """当选择备份文件时，启用删除按钮"""
        if self.backup_list.curselection():
            self.delete_btn.config(state=tk.NORMAL)
        else:
            self.delete_btn.config(state=tk.DISABLED)

    def _do_delete(self):
        """删除选中的备份文件"""
        selected_idx = self.backup_list.curselection()
        if not selected_idx:
            messagebox.showwarning("选择错误", "请先在列表中点击选中要删除的备份文件")
            return
        
        selected_text = self.backup_list.get(selected_idx[0])
        
        if "|" in selected_text:
            filename = selected_text.split(" | ")[0].strip()
        else:
            filename = selected_text.strip()
        
        if "暂无备份文件" in filename or "请点击" in filename:
            return
        
        confirm = messagebox.askyesno(
            "确认删除",
            f"确定要删除以下备份文件吗？\n\n文件名：{filename}\n\n⚠️ 警告：删除后将无法恢复此备份！"
        )
        
        if not confirm:
            return
        
        try:
            # 调试：查看list_backups()返回的数据
            backups = self.backup_tool.list_backups()
            
            # 查找对应的备份文件
            found_path = None
            for backup in backups:
                
                # 如果backup是字符串且包含文件名
                if isinstance(backup, str) and filename in backup:
                    found_path = backup
                    break
                # 如果backup是列表，继续遍历
                elif isinstance(backup, list):
                    for sub_item in backup:
                        if isinstance(sub_item, str) and filename in sub_item:
                            found_path = sub_item
                            break
                    if found_path:
                        break
            
            print(f"此备份的路径: {found_path}")
            
            if not found_path:
                # 尝试在backup目录下直接查找
                import glob
                backup_files = glob.glob(os.path.join("backup", "*.db"))
                for file_path in backup_files:
                    if filename in file_path:
                        found_path = file_path
                        break
            
            if not found_path:
                messagebox.showerror("文件不存在", f"找不到文件：{filename}")
                return
            
            print(f"最终删除路径: {found_path}")
            
            # 删除文件
            os.remove(found_path)
            messagebox.showinfo("删除成功", f"已删除备份文件：\n{filename}")
            self._load_backup_list()
            
        except Exception as e:
            messagebox.showerror("删除失败", 
                            f"删除文件时出错：\n{str(e)}\n\n"
                            f"错误类型：{type(e).__name__}")
            import traceback
            traceback.print_exc()
            
    def _do_backup(self):
        """执行备份"""
        try:
            backup_path = self.backup_tool.backup()
            messagebox.showinfo("备份成功", f"备份文件已保存至: \n{backup_path}\n(备份目录: 项目根目录/backup)")
            self._load_backup_list()
        except Exception as e:
            messagebox.showerror("备份失败", f"备份出错: {str(e)}\n(请关闭所有系统窗口后再试)")
    
    def _do_restore(self):
        """执行恢复"""
        selected_idx = self.backup_list.curselection()
        if not selected_idx:
            messagebox.warning(self, "选择错误", "请先在列表中点击选中要恢复的备份文件")
            return
        
        selected_text = self.backup_list.get(selected_idx[0])
        if "暂无备份文件" in selected_text or "|" not in selected_text:
            return
        
        filename = selected_text.split(" | ")[0]
        backup_path = str(self.backup_tool.backup_dir / filename)
        
        confirm = messagebox.askyesno(
            "恢复确认 (谨慎操作!)",
            f"确定要恢复到以下备份吗?\n备份文件: {filename}\n恢复后当前数据将被覆盖，且无法撤销!\n(建议恢复前先执行'立即备份'，保留当前数据)"
        )
        if not confirm:
            return
        
        try:
            self.backup_tool.restore(backup_path)
            messagebox.showinfo("恢复成功", f"已从 {filename} 恢复数据\n请关闭系统后重新启动，确保数据生效")
            self.destroy()
        except Exception as e:
            messagebox.showerror("恢复失败", f"恢复出错: {str(e)}\n(请关闭所有系统窗口后再试)")