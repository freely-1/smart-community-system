import tkinter as tk
from tkinter import messagebox
from typing import List, Dict
import matplotlib.pyplot as plt
from datetime import date, datetime, timedelta
from datetime import time
import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))  # 从controller向上两级到项目根目录
sys.path.insert(0, project_root)

# 导入当前模块视图与模型、CRUD函数
from src.view.activity_view import ActivityMainView
from src.core.activity_management.activity_models import Activity, ActivitySignup
from src.core.activity_management.activity_crud import (
    add_activity, get_activities_by_status, update_activity_status,
    add_signup, get_signup_count_by_activity, get_activity_by_no
)
# 复用前序单元居民查询函数
from src.core.resident_management.db_crud import get_resident_by_id_card


class ActivityController:
    """活动管理控制器：MVC架构核心，处理业务逻辑与数据交互"""

    def __init__(self, parent_view: tk.Frame, main_controller=None):  # 添加 main_controller 参数
        self.main_controller = main_controller  # 保存主控制器引用
        
        # 1. 初始化视图层（创建活动管理子界面，集成到主界面）
        self.view = ActivityMainView(parent_view)
        self.view.set_controller(self)  # 绑定视图与控制器
        
        # 2. 排序方式
        self.sort_method = "activity_date"  # 默认按活动日期排序
        
        # 3. 初始加载所有活动（进入界面即显示最新数据）
        self._refresh_activity_table()

    def set_sort_method(self, method: str):
        """设置排序方式"""
        self.sort_method = method

    def _refresh_activity_table(self):
        """刷新活动表格：获取所有活动数据，格式化后传递给视图"""
        try:
            # 1. 获取所有状态的活动
            all_activities = []
            for status in Activity.LEGAL_STATUSES:
                try:
                    activities = get_activities_by_status(status)
                    all_activities.extend(activities)
                except Exception as e:
                    print(f"获取状态 {status} 的活动失败: {e}")
                    continue

            # 2. 格式化数据：补充当前报名人数、状态中文描述
            formatted_data = []
            for act in all_activities:
                try:
                    current_people = get_signup_count_by_activity(act.activity_no)
                    
                    # 处理创建时间显示 - 精确到时分
                    created_time_display = "未知"
                    if hasattr(act, 'created_time') and act.created_time:
                        created_time_display = act.created_time.strftime("%Y-%m-%d %H:%M")
                    
                    # 处理活动时间显示 - 精确到时分
                    activity_time_display = act.activity_date.strftime("%Y-%m-%d")
                    if hasattr(act, 'activity_start_time') and act.activity_start_time:
                        start_time = act.activity_start_time.strftime("%H:%M")
                        end_time = act.activity_end_time.strftime("%H:%M") if hasattr(act, 'activity_end_time') and act.activity_end_time else "23:59"
                        activity_time_display = f"{act.activity_date.strftime('%Y-%m-%d')} {start_time}-{end_time}"
                    
                    formatted_data.append({
                        "activity_no": act.activity_no,
                        "name": act.name,
                        "activity_date": activity_time_display, 
                        "location": act.location,
                        "max_people": act.max_people,
                        "current_people": current_people,
                        "status_text": act.status_text,
                        "status": act.status,
                        "created_time": created_time_display
                    })
                except Exception as e:
                    print(f"格式化活动数据失败 {act.activity_no if act else '未知'}: {e}")
                    continue

            # 3. 按选择的排序方式排序
            if self.sort_method == "created_time":
                # 按创建时间降序（最新创建的在前面）
                formatted_data.sort(key=lambda x: x.get("created_time", ""), reverse=True)
            else:
                # 默认按活动日期升序（近期活动在前）
                formatted_data.sort(key=lambda x: x.get("activity_date", ""))

            # 4. 更新视图表格
            self.view.update_table(formatted_data)

        except Exception as e:
            messagebox.showerror("刷新失败", f"活动列表刷新出错: {str(e)}")

    def auto_update_activity_status(self):
        """自动更新活动状态：根据当前时间自动更新活动状态"""
        try:
            current_time = datetime.now()
            today = current_time.date()
            
            # 获取所有活动
            all_activities = []
            for status in Activity.LEGAL_STATUSES:
                try:
                    activities = get_activities_by_status(status)
                    all_activities.extend(activities)
                except Exception as e:
                    print(f"获取状态 {status} 的活动失败: {e}")
                    continue
            
            updated = False
            
            for activity in all_activities:
                try:
                    # 检查活动对象是否有效
                    if not hasattr(activity, 'activity_no') or not activity.activity_no:
                        print(f"跳过无效活动对象: {activity}")
                        continue
                        
                    # 跳过已经过期的活动（避免触发模型校验错误）
                    if activity.activity_date < today:
                        # 如果活动已过期但状态不是已结束，强制设为已结束
                        if activity.status != 2:  # 2 是已结束状态
                            update_activity_status(activity.activity_no, 2)
                            updated = True
                            print(f"过期活动 {activity.activity_no} 状态强制更新为已结束")
                        continue
                        
                    new_status = self._calculate_activity_status(activity, current_time, today)
                    if new_status != activity.status:
                        # 更新活动状态
                        update_activity_status(activity.activity_no, new_status)
                        updated = True
                        print(f"活动 {activity.activity_no} 状态从 {activity.status_text} 更新为 {Activity.STATUS_DESC[new_status]}")
                        
                except Exception as e:
                    print(f"更新活动 {getattr(activity, 'activity_no', '未知')} 状态时出错: {str(e)}")
                    continue  # 继续处理其他活动
            
            # 如果有状态更新，刷新表格
            if updated:
                self._refresh_activity_table()
                
        except Exception as e:
            print(f"自动更新活动状态出错: {str(e)}")

    def _calculate_activity_status(self, activity: Activity, current_time: datetime, today: date) -> int:
        """计算活动应该处于的状态"""
        activity_date = activity.activity_date
        
        # 1. 如果活动已经结束，保持已结束状态
        if activity.status == 2 or activity_date < today:
            return 2  # 保持已结束状态
        
        # 2. 构建完整的时间对象
        # 如果没有设置具体时间，使用默认时间
        if activity.activity_start_time:
            activity_start_time = activity.activity_start_time
        else:
            activity_start_time = datetime.combine(activity_date, time(9, 0))
        
        if activity.activity_end_time:
            activity_end_time = activity.activity_end_time
        else:
            activity_end_time = datetime.combine(activity_date, time(23, 59))
        
        if activity.signup_start_time:
            signup_start_time = activity.signup_start_time
        else:
            signup_start_time = datetime.combine(activity_date, time(0, 0))
        
        # 3. 报名截止时间：活动开始前1小时
        signup_deadline = activity_start_time - timedelta(hours=1)
        
        # 4. 状态判断逻辑（按时间顺序，且不允许状态回退）
        
        # 如果当前状态已经是报名中或更高，不允许回退到未开始
        if activity.status >= 1:
            # 检查是否应该升级到已结束
            if current_time > activity_end_time:
                return 2  # 已结束
            elif current_time >= activity_start_time:
                return 2  # 进行中/已结束
            elif current_time >= signup_start_time and current_time < signup_deadline:
                return 1  # 保持报名中
            else:
                # 虽然报名时间已过，但活动还未开始，保持报名中状态
                return 1  # 保持报名中，不允许回退到未开始
        
        # 对于未开始状态的活动，正常计算状态
        else:
            if current_time > activity_end_time:
                return 2  # 已结束
            elif current_time >= activity_start_time:
                return 2  # 进行中/已结束
            elif current_time >= signup_start_time and current_time < signup_deadline:
                return 1  # 报名中
            else:
                return 0  # 未开始
        
    def get_activity_info(self, activity_no: str) -> Dict:
        """获取活动详细信息"""
        try:
            activity = get_activity_by_no(activity_no)
            if activity:
                current_people = get_signup_count_by_activity(activity_no)
                
                # 构建包含时分的活动时间显示
                activity_time_display = activity.activity_date.strftime("%Y-%m-%d")
                if hasattr(activity, 'activity_start_time') and activity.activity_start_time:
                    start_time = activity.activity_start_time.strftime("%H:%M")
                    end_time = activity.activity_end_time.strftime("%H:%M") if hasattr(activity, 'activity_end_time') and activity.activity_end_time else "23:59"
                    activity_time_display = f"{activity.activity_date.strftime('%Y-%m-%d')} {start_time}-{end_time}"
                
                return {
                    "activity_no": activity.activity_no,
                    "name": activity.name,
                    "activity_date": activity_time_display,
                    "location": activity.location,
                    "max_people": activity.max_people,
                    "current_people": current_people,
                    "status": activity.status,
                    "status_text": activity.status_text,
                    "description": activity.description
                }
            return None
        except Exception as e:
            print(f"获取活动信息出错: {str(e)}")
            return None

    def is_signup_period_over(self, activity_date):
        """检查是否超过报名截止时间（活动开始前1小时）"""
        try:
            from datetime import datetime, time, timedelta
            
            # 确保 activity_date 是 date 对象
            if isinstance(activity_date, str):
                # 如果是字符串，解析为日期
                activity_date = datetime.strptime(activity_date, "%Y-%m-%d").date()
            elif hasattr(activity_date, 'date'):
                # 如果是 datetime 对象，提取日期部分
                activity_date = activity_date.date()
            
            # 计算报名截止时间（活动开始前1小时）
            # 假设活动在当天开始
            signup_deadline = datetime.combine(activity_date, time(23, 59, 59)) - timedelta(hours=1)
            
            # 检查当前时间是否超过截止时间
            now = datetime.now()
            return now >= signup_deadline
        except Exception as e:
            print(f"检查报名截止时间出错: {e}")
            return False  # 如果出错，返回未截止

    def handle_create_activity(self, name: str, activity_date: date, 
                            start_hour: int, start_minute: int,
                            end_hour: int, end_minute: int,
                            signup_date: date, signup_hour: int, signup_minute: int,
                            location: str, max_people: int, status: int, description: str):
        """处理创建活动请求：使用点击确定时的实际时间作为创建时间"""
        try:
            # 构建时间对象
            activity_start_time = datetime.combine(activity_date, time(start_hour, start_minute))
            activity_end_time = datetime.combine(activity_date, time(end_hour, end_minute))
            signup_start_time = datetime.combine(signup_date, time(signup_hour, signup_minute))
            
            # 使用点击确定时的实际时间作为创建时间
            actual_created_time = datetime.now()
            
            # 1. 实例化活动模型
            new_activity = Activity(
                name=name,
                activity_date=activity_date,
                location=location,
                max_people=max_people,
                status=status,
                description=description,
                signup_start_time=signup_start_time,
                activity_start_time=activity_start_time,
                activity_end_time=activity_end_time,
                created_time=actual_created_time  # 使用实际点击时间
            )

            # 2. 调用CRUD函数新增活动
            add_activity(new_activity)

            # 3. 提示成功，刷新表格
            messagebox.showinfo(
                "创建成功",
                f"活动「{name}」创建成功！\n"
                f"活动编号：{new_activity.activity_no}\n"
                f"活动时间：{activity_date} {start_hour:02d}:{start_minute:02d}-{end_hour:02d}:{end_minute:02d}\n"
                f"开放报名：{signup_date} {signup_hour:02d}:{signup_minute:02d}\n"
                f"报名截止：活动开始前1小时\n"
                f"创建时间：{actual_created_time.strftime('%Y-%m-%d %H:%M')}\n"
                f"初始状态：{new_activity.status_text}"
            )
            self._refresh_activity_table()

        except Exception as e:
            messagebox.showerror("创建失败", f"活动创建出错：{str(e)}")

    def handle_signup_activity(self, id_card: str, activity_no: str):
        """处理居民报名请求：验证报名合规性，更新视图"""
        try:
            # 获取活动信息进行前置检查
            activity_info = self.get_activity_info(activity_no)
            if not activity_info:
                messagebox.showerror("报名失败", "未找到对应的活动信息")
                return False, "未找到对应的活动信息"  # 添加返回值
                    
            # 检查活动状态
            if activity_info["status"] != 1:  # 不是"报名中"状态
                messagebox.showerror("报名失败", "该活动当前不接受报名")
                return False, "该活动当前不接受报名"
                    
            # 检查报名截止时间
            if self.is_signup_period_over(activity_info["activity_date"]):
                messagebox.showerror("报名失败", "该活动已超过报名截止时间（活动开始前1小时）")
                return False, "该活动已超过报名截止时间"
                    
            # 检查人数是否已满
            if activity_info["current_people"] >= activity_info["max_people"]:
                messagebox.showerror("报名失败", "该活动报名人数已满")
                return False, "该活动报名人数已满"

            # 1. 实例化报名模型（触发居民、活动关联校验）
            new_signup = ActivitySignup(
                id_card=id_card,
                activity_no=activity_no
            )

            # 2. 调用CRUD函数新增报名
            add_signup(new_signup)

            # 3. 获取居民姓名（用于个性化提示）
            resident = get_resident_by_id_card(id_card)
            resident_name = resident.name if resident else "居民"

            # 4. 格式化身份证号显示（前4位 + 星号 + 末尾2位）
            def mask_sensitive_info(info: str, keep_first: int = 4, keep_last: int = 2) -> str:
                """敏感信息脱敏处理"""
                if not info or len(info) < (keep_first + keep_last):
                    return info
                
                first_part = info[:keep_first]
                last_part = info[-keep_last:]
                star_count = len(info) - (keep_first + keep_last)
                
                return f"{first_part}{'*' * star_count}{last_part}"
            
            # 生成脱敏的身份证号
            masked_id = mask_sensitive_info(id_card, keep_first=4, keep_last=2)

            # 5. 提示成功，刷新表格（更新报名人数）
            messagebox.showinfo(
                "报名成功",
                f"{resident_name}（身份证号：{masked_id}）\n已成功报名活动{activity_no}"
            )
            self._refresh_activity_table()
            
            return True, "报名成功"

        except Exception as e:
            error_msg = f"活动报名出错: {str(e)}"
            messagebox.showerror("报名失败", error_msg)
            return False, error_msg

    def handle_activity_stat(self, stat_type: int, ax: plt.Axes, fig: plt.Figure):
        """处理活动统计请求: 生成对应图表（柱状图/折线图）"""
        try:
            # 清空原有图表
            ax.clear()

            if stat_type == 0:
                # 统计1: 各活动报名人数对比
                all_activities = []
                for status in Activity.LEGAL_STATUSES:
                    all_activities.extend(get_activities_by_status(status))

                if not all_activities:
                    ax.text(0.5, 0.5, "暂无活动数据，无法统计", ha="center", va="center", 
                        transform=ax.transAxes, fontsize=12)
                    return

                # 格式化数据
                activity_names = []
                current_counts = []
                max_counts = []
                for act in all_activities:
                    short_name = act.name[:8] + "..." if len(act.name) > 8 else act.name
                    activity_names.append(short_name)
                    current_counts.append(get_signup_count_by_activity(act.activity_no))
                    max_counts.append(act.max_people)

                # 绘制双柱状图
                x = range(len(activity_names))
                width = 0.35
                
                # 设置图形标题
                fig.suptitle("社区活动报名人数统计", fontsize=14, fontweight="bold", y=0.98)
                
                # 绘制柱状图
                bars1 = ax.bar(
                    [i - width/2 for i in x],
                    current_counts,
                    width,
                    label="当前报名人数",
                    color="#2E86AB",
                    alpha=0.8
                )
                bars2 = ax.bar(
                    [i + width/2 for i in x],
                    max_counts,
                    width,
                    label="人数上限",
                    color="#C73E1D",
                    alpha=0.7
                )

                # 添加数值标签
                for bar, count in zip(bars1, current_counts):
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'{count}', ha='center', va='bottom', fontsize=8)
                
                for bar, count in zip(bars2, max_counts):
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'{count}', ha='center', va='bottom', fontsize=8)

                # 图表配置
                ax.set_xlabel("活动名称", fontsize=11)
                ax.set_ylabel("人数", fontsize=11)
                ax.set_xticks(x)
                ax.set_xticklabels(activity_names, rotation=45, ha="right")
                ax.legend()
                ax.grid(True, alpha=0.3, linestyle="--", axis='y')

            elif stat_type == 1:
                # 统计2: 已结束活动参与率趋势
                ended_activities = get_activities_by_status(2)
                if not ended_activities:
                    ax.text(0.5, 0.5, "暂无已结束活动，无法统计参与率", ha="center", va="center", 
                        transform=ax.transAxes, fontsize=12)
                    return

                # 按活动日期排序
                ended_activities.sort(key=lambda x: x.activity_date)
                
                # 构建时间标签
                activity_time_labels = []
                for act in ended_activities:
                    if hasattr(act, 'activity_start_time') and act.activity_start_time:
                        start_time = act.activity_start_time.strftime("%H:%M")
                        activity_time_labels.append(f"{act.activity_date.strftime('%m-%d')}\n{start_time}")
                    else:
                        activity_time_labels.append(act.activity_date.strftime("%m-%d"))
                
                # 计算参与率
                participation_rates = []
                for act in ended_activities:
                    current = get_signup_count_by_activity(act.activity_no)
                    rate = (current / act.max_people) * 100 if act.max_people != 0 else 0.0
                    participation_rates.append(round(rate, 1))

                # 设置图形标题
                fig.suptitle("社区活动参与率统计", fontsize=14, fontweight="bold", y=0.98)
                
                # 绘制折线图
                line = ax.plot(
                    activity_time_labels,
                    participation_rates,
                    marker="o",
                    linewidth=2,
                    markersize=6,
                    color="#A23B72",
                    alpha=0.8
                )[0]

                # 添加数值标签
                for idx, (date_str, rate) in enumerate(zip(activity_time_labels, participation_rates)):
                    ax.text(
                        idx,
                        rate + 2,
                        f"{rate}%",
                        ha="center",
                        va="bottom",
                        fontsize=9
                    )

                # 图表配置
                ax.set_xlabel("活动日期与时间", fontsize=11)
                ax.set_ylabel("参与率（%）", fontsize=11)
                ax.set_ylim(0, 105)
                ax.grid(True, alpha=0.3, linestyle="--")
                ax.legend([line], ['参与率趋势'])

            # 调整布局
            plt.tight_layout(rect=[0, 0.03, 1, 0.97])

        except Exception as e:
            # 显示错误信息
            ax.clear()
            ax.text(0.5, 0.5, f"图表生成失败：{str(e)}", 
                ha="center", va="center", transform=ax.transAxes, fontsize=12)
    
    def get_current_resident_info(self):
        """获取当前登录的居民信息"""
        try:
            if self.main_controller and hasattr(self.main_controller, 'current_resident_info'):
                return self.main_controller.current_resident_info
            return None
        except Exception as e:
            print(f"获取居民信息失败: {e}")
            return None

    def is_resident_user(self):
        """判断当前是否是居民用户"""
        try:
            if self.main_controller and hasattr(self.main_controller, 'current_role'):
                return self.main_controller.current_role == "resident"
            return False
        except Exception as e:
            print(f"判断用户角色失败: {e}")
            return False
        
    def set_resident_permissions(self):
        """设置居民权限 - 居民只能报名活动，不能创建活动"""
        if hasattr(self.view, 'create_btn'):
            self.view.create_btn.config(state='disabled')
            # 如果有 tooltip 功能，可以添加提示
            # self.view.create_btn.config(tooltip="居民无权限创建活动")
    
        # 居民可以查看和报名活动
        if hasattr(self.view, 'signup_btn'):
            self.view.signup_btn.config(state='normal')

    def get_user_activities(self, id_card: str) -> List[Dict]:
        """获取用户报名的所有活动"""
        try:
            # 导入必要的CRUD函数
            from src.core.activity_management.activity_crud import get_signups_by_resident, get_activity_by_no
            
            # 获取居民的报名记录
            signups = get_signups_by_resident(id_card)
            
            activities = []
            for signup in signups:
                # 获取活动信息
                activity = get_activity_by_no(signup.activity_no)
                if activity:
                    # 处理活动时间显示
                    activity_date_display = activity.activity_date.strftime("%Y-%m-%d")
                    if hasattr(activity, 'activity_start_time') and activity.activity_start_time:
                        start_time = activity.activity_start_time.strftime("%H:%M")
                        end_time = activity.activity_end_time.strftime("%H:%M") if hasattr(activity, 'activity_end_time') and activity.activity_end_time else "23:59"
                        activity_date_display = f"{activity.activity_date.strftime('%Y-%m-%d')} {start_time}-{end_time}"
                    
                    # 处理报名时间显示
                    signup_time_display = ""
                    if hasattr(signup, 'signup_time') and signup.signup_time:
                        signup_time_display = signup.signup_time.strftime("%Y-%m-%d %H:%M:%S")
                    
                    activities.append({
                        "activity_no": activity.activity_no,
                        "name": activity.name,
                        "activity_date": activity_date_display,
                        "location": activity.location,
                        "status": activity.status,
                        "status_text": activity.status_text,
                        "signup_time": signup_time_display
                    })
            
            return activities
            
        except Exception as e:
            print(f"获取用户活动失败: {e}")
            return []
    
    def cancel_activity_signup(self, id_card: str, activity_no: str):
        """取消活动报名"""
        try:
            # 导入CRUD函数
            from src.core.activity_management.activity_crud import (
                delete_signup_by_info, get_signup_by_resident_activity
            )
            
            # 检查是否允许取消（如：活动开始前2小时）
            activity_info = self.get_activity_info(activity_no)
            if not activity_info:
                return False, "未找到活动信息"
            
            # 检查活动状态
            if activity_info["status"] != 1:  # 不是"报名中"状态
                return False, "当前活动状态不允许取消"
            
            # 检查取消时间限制（活动开始前2小时）
            activity_date_str = activity_info["activity_date"]
            try:
                # 解析活动时间
                from datetime import datetime
                if " " in activity_date_str and "-" in activity_date_str:
                    date_part = activity_date_str.split(" ")[0]
                    activity_date = datetime.strptime(date_part, "%Y-%m-%d")
                    
                    # 获取活动开始时间
                    if " " in activity_date_str and "-" in activity_date_str:
                        time_part = activity_date_str.split(" ")[1]
                        start_time_str = time_part.split("-")[0]
                        
                        # 合并日期和时间
                        activity_start_str = f"{date_part} {start_time_str}"
                        activity_start = datetime.strptime(activity_start_str, "%Y-%m-%d %H:%M")
                        
                        # 取消截止时间（活动开始前2小时）
                        cancel_deadline = activity_start - timedelta(hours=2)
                        
                        if datetime.now() > cancel_deadline:
                            return False, "已超过取消报名时间限制（活动开始前2小时）"
            except Exception as time_error:
                print(f"解析取消时间失败: {time_error}")
                # 如果时间解析失败，仍然允许取消
            
            # 查找报名记录
            signup = get_signup_by_resident_activity(id_card, activity_no)
            if not signup:
                return False, "未找到报名记录"
            
            # 删除报名记录
            success = delete_signup_by_info(id_card, activity_no)
            
            if success:
                # 刷新活动列表
                self._refresh_activity_table()
                return True, "取消报名成功"
            else:
                return False, "取消报名失败"
                
        except Exception as e:
            print(f"取消报名出错: {e}")
            return False, f"取消报名出错: {str(e)}"
    
    def view_activity_details(self, activity_no: str):
        """查看活动详情"""
        activity_info = self.get_activity_info(activity_no)
        if activity_info:
            details = f"""活动详情：
            
                    活动编号: {activity_info['activity_no']}
                    活动名称: {activity_info['name']}
                    活动时间: {activity_info['activity_date']}
                    活动地点: {activity_info['location']}
                    人数限制: {activity_info['current_people']}/{activity_info['max_people']}
                    活动状态: {activity_info['status_text']}
                    """
            
            # 添加描述（如果有）
            if activity_info.get('description'):
                details += f"\n活动描述:\n{activity_info['description']}"
            
            messagebox.showinfo("活动详情", details)


# 控制器测试：验证视图-控制器-模型联动（学员需运行此代码）
if __name__ == "__main__":
    root = tk.Tk()
    root.title("活动管理控制器测试")
    root.geometry("1200x700")
    controller = ActivityController(root)
    root.mainloop()