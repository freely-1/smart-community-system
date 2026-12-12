from typing import Dict, List, Tuple  
import tkinter as tk  
from tkinter import messagebox  
import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, project_root)

from src.view.statistic_view import StatisticMainView  
from src.core.statistic_management.statistic_model import StatisticModel  

class StatisticController:  
    """数据统计控制器（MVC 架构核心，承上启下）  
    职责：1. 响应视图交互请求；2. 调用模型层获取统计数据；3. 处理异常并反馈  
    """  

    def __init__(self, parent_view: tk.Frame):  
        """初始化控制器  
        :param parent_view: 父视图（系统主界面的 ResidentMainView）  
        """  
        # 1. 初始化视图层（创建统计可视化子界面，集成到主界面）  
        self.view = StatisticMainView(parent_view)  
        self.view.set_controller(self) # 绑定视图与控制器，确保通信正常  

        # 2. 初始加载默认统计图表（居民总数，提升首次打开体验）  
        self._init_default_chart()  

    def _init_default_chart(self):  
        """初始加载默认图表（居民总数），避免界面空白"""  
        try:  
            # 调用模型层获取居民总数  
            resident_total = StatisticModel.get_resident_total()  
            # 绘制默认图表  
            self.view.draw_chart("resident_total", resident_total)  
        except Exception as e:  
            # 初始化失败提示（便于学员排查问题）  
            messagebox.warning(  
                self.view.parent,  
                "初始化提示",  
                f"默认图表（居民总数）加载失败：{str(e)}\n 建议：1. 检查数据库是否有居民数据；2. 确认 get_all_residents 函数正常"  
            )  

    def get_statistic_data(self, stat_type: str) -> any:  
        """根据统计维度，调用模型层获取对应数据（核心方法）  
        :param stat_type: 统计维度标识（如"resident_total")  
        :return: 统计数据（格式随维度变化）  
        :raises ValueError: 若维度标识不支持，抛出异常  
        """  
        # 根据维度标识调用模型层对应方法  
        if stat_type == "resident_total":  
            # 居民总数（返回整数）  
            return StatisticModel.get_resident_total()  

        elif stat_type == "resident_building":  
            # 按楼栋居民分布（返回字典：（楼栋名：数量））  
            data = StatisticModel.get_resident_by_building()  
            if not data:  
                raise ValueError("未统计到楼栋居民数据，可能原因：1. 居民地址不含“号楼”；2. 数据库无居民数据")  
            return data  

        elif stat_type == "repair_status":  
            # 报修状态分布（返回字典：{状态名: 数量})  
            data = StatisticModel.get_repair_status_distribution()  
            if all(cnt == 0 for cnt in data.values()):  
                raise ValueError("未统计到报修数据，请先在报修管理模块添加测试数据")  
            return data  

        elif stat_type == "announcement_trend":  
            # 近 30 天公告趋势（返回列表：[日期, 数量), ...])  
            data = StatisticModel.get_announcement_trend(days=30)  
            if all(cnt == 0 for _, cnt in data):  
                raise ValueError("未统计到公告数据，请先在公告管理模块添加近 30 天的测试数据")  
            return data  

        elif stat_type == "repair_top3_building":  
            # 报修 TOP3 楼栋（返回列表：[楼栋名, 数量), ...])  
            data = StatisticModel.get_top3_repair_building()  
            if not data:  
                raise ValueError("未统计到楼栋报修数据，可能原因：1. 无报修数据；2. 居民地址不含“号楼”")  
            return data  

        else:  
            # 不支持的维度，抛出明确异常  
            raise ValueError(  
                f"不支持的统计维度：{stat_type}\n 当前仅支持以下维度：\n1. resident_total（居民总数）\n2. resident_building（按楼栋居民分布）\n3. repair_status（报修单状态分布）\n4. announcement_trend（近 30 天公告发布趋势）\n5. repair_top3_building（报修量 TOP3 楼栋）"  
            )  

# 测试：控制器与视图联动（验证全流程是否正常）  
if __name__ == "__main__":  
    root = tk.Tk()  
    root.title("统计控制器-视图联动测试")  
    root.geometry("1100x700")  
    # 初始化控制器（自动创建视图并绑定）  
    controller = StatisticController(root)  
    root.mainloop()