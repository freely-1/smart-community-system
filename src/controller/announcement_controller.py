# src/controller/announcement_controller.py
import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, project_root)

import tkinter as tk
from tkinter import messagebox
from typing import List, Dict

from src.view.announcement_view import AnnouncementMainView
from src.core.announcement_management.announcement_model import Announcement
from src.core.announcement_management.announcement_crud import (add_announcement, get_announcements_by_scope, delete_announcement)

class AnnouncementController:
    """公告管理控制器 (MVC 核心，衔接视图与模型)"""
    
    def __init__(self, parent_container: tk.Frame, user_role: str = "admin", user_id_card: str = None):
        """初始化控制器
        :param parent_container: 父容器 (标签页中的 Frame)
        :param user_role: 用户角色 (admin/user)
        :param user_id_card: 用户身份证号（仅对居民用户有效）
        """
        self.parent_container = parent_container
        self.user_role = user_role  # "admin" 或 "user"
        self.user_id_card = user_id_card  # 居民身份证号
        
        # 1. 初始化视图层 - 传递父容器
        self.view = AnnouncementMainView(parent_container)
        self.view.set_controller(self)
        
        # 2. 将视图打包到父容器中
        self.view.pack(fill=tk.BOTH, expand=True)
        
        # 3. 根据用户角色设置权限
        if self.user_role == "user":
            self.view.set_resident_permissions()
        
        # 4. 初始化加载公告（根据用户角色）
        self._refresh_all_announcements()
    
    def set_resident_permissions(self):
        """设置居民权限 - 居民只能查看公告，不能发布公告"""
        if hasattr(self.view, 'add_btn'):
            self.view.add_btn.config(state='disabled')
            self.view.add_btn.config(tooltip="居民无权限发布公告")
    
    # --- 新增公告逻辑 ---
    def handle_add_announcement(self, title: str, content: str, scope: int, related_ids: List[str]):
        """处理发布公告请求"""
        try:
            # 1. 实例化公告模型
            new_ann = Announcement(
                title=title,
                content=content,
                push_scope=scope,
                related_ids=related_ids
            )
            
            # 2. 调用 CRUD 函数新增到数据库
            add_announcement(new_ann)
            
            # 3. 提示成功并刷新视图
            messagebox.showinfo(
                '发布成功',
                f'公告「{title}」已成功发布！\n编号: {new_ann.ann_no}\n推送范围: {"全体居民" if scope == 0 else "定向居民"}'
            )
            self._refresh_all_announcements()
        except Exception as e:
            messagebox.showerror('发布失败', f'公告发布失败: {str(e)}')
    
    # --- 查询公告逻辑 ---
    def handle_query_announcement(self, query_type: int, id_card: str):
        """处理查询公告请求"""
        try:
            # 1. 根据查询类型调用 CRUD 函数
            if query_type == 0:
                # 场景 1: 查询全体公告
                ann_list = get_announcements_by_scope(push_scope=0)
                query_desc = "所有全体推送公告"
            else:
                # 场景 2: 查询定向给当前居民的公告
                ann_list = get_announcements_by_scope(push_scope=1, id_card=id_card)
                query_desc = f"定向推送给您 (ID: {id_card[-4:]}) 的公告"
            
            # 2. 格式化数据并更新视图
            formatted_data = self._format_ann_data(ann_list)
            self.view.update_table(formatted_data)
            
            # 3. 提示查询结果
            messagebox.showinfo(
                "查询完成",
                f"共查询到 {len(formatted_data)} 条 {query_desc} (按发布时间倒序排列)"
            )
        except Exception as e:
            messagebox.showerror("查询失败", f"公告查询失败: {str(e)}")
    
    # --- 删除公告逻辑 ---
    def handle_delete_announcement(self):
        """处理删除公告请求"""
        try:
            # 1. 从视图表格获取选中项
            selected_items = self.view.ann_table.selection()
            if not selected_items:
                messagebox.showwarning("删除失败", "请先选择要删除的公告")
                return
            
            # 2. 获取选中公告的编号
            ann_no = self.view.ann_table.item(selected_items[0])['values'][0]
            
            # 3. 调用 CRUD 函数删除
            success = delete_announcement(ann_no)
            if success:
                # 4. 提示成功并刷新视图
                messagebox.showinfo("删除成功", f"公告 [{ann_no}] 已成功删除 (仅允许删除 3 天前的公告)")
                self._refresh_all_announcements()
                
        except Exception as e:
            messagebox.showerror("删除失败", f"公告删除失败: {str(e)}")
    
    # --- 辅助函数 ---
    def _refresh_all_announcements(self):
        """刷新视图中的全体公告列表（根据用户角色）"""
        try:
            if self.user_role == "admin":
                # 管理员：查看所有公告（包含全体公告和所有定向公告）
                ann_list = self._load_all_announcements_for_admin()
            else:
                # 居民用户：查看全体公告 + 定向给自己的公告
                ann_list = self._load_announcements_for_resident()
            
            # 格式化数据并更新视图
            formatted_data = self._format_ann_data(ann_list)
            self.view.update_table(formatted_data)
            
            # 如果没有公告，显示提示
            if not ann_list:
                messagebox.showinfo("提示", "当前没有任何公告")
                
        except Exception as e:
            messagebox.showerror("刷新失败", f"公告列表刷新失败: {str(e)}")
    
    def _load_all_announcements_for_admin(self):
        """管理员：加载所有公告"""
        try:
            # 获取全体公告 (push_scope=0)
            all_ann_list = get_announcements_by_scope(push_scope=0)
            
            # 获取所有定向公告 (push_scope=1)
            targeted_ann_list = self._get_all_targeted_announcements()
            
            # 合并公告列表
            combined_list = all_ann_list + targeted_ann_list
            
            # 按发布时间倒序排序
            combined_list.sort(key=lambda x: x.publish_time, reverse=True)
            
            return combined_list
            
        except Exception as e:
            print(f"管理员加载公告失败: {str(e)}")
            return []
    
    def _load_announcements_for_resident(self):
        """居民用户：加载可见公告（全体 + 定向给自己的）"""
        try:
            if not self.user_id_card:
                # 如果没有身份证号，只显示全体公告
                ann_list = get_announcements_by_scope(push_scope=0)
            else:
                # 获取全体公告
                all_ann_list = get_announcements_by_scope(push_scope=0)
                
                # 获取定向给自己的公告
                targeted_ann_list = get_announcements_by_scope(push_scope=1, id_card=self.user_id_card)
                
                # 合并公告列表
                ann_list = all_ann_list + targeted_ann_list
                
                # 按发布时间倒序排序
                ann_list.sort(key=lambda x: x.publish_time, reverse=True)
            
            return ann_list
            
        except Exception as e:
            print(f"居民加载公告失败: {str(e)}")
            return []
    
    def _get_all_targeted_announcements(self):
        """获取所有定向公告（管理员专用）"""
        try:
            from src.core.resident_management.db_connection import DBConnection
            with DBConnection() as db:
                sql = """
                SELECT ann_no, title, content, push_scope, publish_time, related_ids
                FROM announcement
                WHERE push_scope = 1
                ORDER BY publish_time DESC
                """
                cursor = db.execute(sql)
                
                announcements = []
                for row in cursor.fetchall():
                    ann = Announcement(
                        ann_no=row[0],
                        title=row[1],
                        content=row[2],
                        push_scope=row[3],
                        publish_time=row[4],  # 这里可能是字符串！
                        related_ids=row[5]
                    )
                    announcements.append(ann)
                
                return announcements
                
        except Exception as e:
            print(f"获取所有定向公告失败: {str(e)}")
            return []
    
    def _format_ann_data(self, ann_list: List[Announcement]) -> List[Dict[str, str]]:
        """将 Announcement 对象列表格式化为视图表格所需的字典列表"""
        formatted_data = []
        
        for ann in ann_list:
            # 根据推送范围显示不同的描述
            if ann.push_scope == 0:
                scope_desc = "全体居民"
            else:
                scope_desc = "定向居民"
                
                # 如果是定向公告，显示目标居民数量
                if self.user_role == "admin" and ann.related_ids:
                    # related_ids 已经是列表，不需要 split
                    target_count = len(ann.related_ids)
                    scope_desc = f"定向居民 ({target_count}人)"
            
            data = {
                "ann_no": ann.ann_no,
                "title": ann.title,
                "push_scope": str(ann.push_scope),
                "publish_time": ann.publish_time.strftime("%Y-%m-%d %H:%M:%S"),
                # 可选：添加内容预览
                "content_preview": ann.content[:50] + "..." if len(ann.content) > 50 else ann.content
            }
            formatted_data.append(data)
        
        return formatted_data