#src\view\statistic_view.py
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from tkinter import StringVar  
from typing import Dict, List, Tuple  
import matplotlib.pyplot as plt  
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import matplotlib.dates as mdates  
from datetime import datetime  

# 关键配置：解决 Matplotlib 中文乱码问题
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

class StatisticMainView(tk.Frame):  
    """数据统计与可视化主界面（集成到系统主界面，支持 5 类统计维度切换）"""  

    def __init__(self, parent: tk.Frame):  
        super().__init__(parent)  
        self.parent = parent
        self.configure(bg='#f0f2f5')
        self.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # 1. 工具栏（统计维度选择区）
        self._create_toolbar()

        # 2. 图表展示区
        self._create_chart_area()

        # 控制器绑定
        self.controller = None

        # 图表状态跟踪
        self.current_chart_type = None
        self.chart_elements = []

    def _create_toolbar(self):
        """创建工具栏"""
        self.top_toolbar = tk.Frame(self, bg='white', relief='raised', bd=1)
        self.top_toolbar.pack(fill=tk.X, side=tk.TOP, padx=0, pady=(0, 12))

        # 操作按钮组
        left_frame = tk.Frame(self.top_toolbar, bg='white')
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

        # 维度选择标签
        self.stat_type_label = tk.Label(left_frame, text="统计维度:", 
                                       bg='white', fg='#595959',
                                       font=('Microsoft YaHei', 9))
        self.stat_type_label.pack(side=tk.LEFT, padx=(0, 10))

        # 下拉框：绑定统计维度
        self.stat_type_var = StringVar(value="居民总数")
        self.stat_type_combobox = ttk.Combobox(
            left_frame,
            textvariable=self.stat_type_var,
            state="readonly",
            values=[
                "居民总数",
                "按楼栋居民分布",
                "报修单状态分布",
                "近30天公告发布趋势",
                "报修量TOP3楼栋"
            ],
            width=18,
            font=('Microsoft YaHei', 9)
        )
        self.stat_type_combobox.pack(side=tk.LEFT, padx=5)

        # 生成图表按钮
        self.query_btn = tk.Button(left_frame, text="📊 生成统计图表",
                                  **button_style,
                                  command=self.on_query_click)
        self.query_btn.pack(side=tk.LEFT, padx=3)
        self._bind_hover_effect(self.query_btn, hover_style, button_style)

        # 右侧刷新按钮
        right_frame = tk.Frame(self.top_toolbar, bg='white')
        right_frame.pack(side=tk.RIGHT, padx=15, pady=8)

        self.refresh_btn = tk.Button(right_frame, text="🔄 刷新", 
                                    bg='white', fg='#52c41a',
                                    font=('Microsoft YaHei', 9, 'bold'),
                                    relief='raised', bd=1,
                                    cursor='hand2',
                                    command=self._refresh_chart)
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

    def _create_chart_area(self):
        """创建图表展示区"""
        # 图表标题
        chart_title = tk.Label(self, text="数据统计图表", 
                              font=('Microsoft YaHei', 12, 'bold'),
                              bg='#f0f2f5',
                              fg='#262626')
        chart_title.pack(anchor='w', pady=(0, 8))

        # 图表容器
        self.chart_frame = tk.Frame(self, bg='white', relief='raised', bd=1)
        self.chart_frame.pack(fill=tk.BOTH, expand=True, side=tk.TOP, pady=(0, 12))

        # 创建Matplotlib图表对象
        self.fig, self.ax = plt.subplots(figsize=(10, 6), dpi=100, tight_layout=True)
        
        # 设置图表样式
        self.fig.patch.set_facecolor('#ffffff')
        self.ax.set_facecolor('#f8f9fa')

        # 创建画布
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.chart_frame)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 添加导航工具栏
        self.nav_toolbar  = NavigationToolbar2Tk(self.canvas, self.chart_frame)
        self.nav_toolbar .update()
        self.nav_toolbar .pack(side=tk.BOTTOM, fill=tk.X)

        # 状态栏
        self.status_bar = tk.Label(self, text="就绪", 
                                  bg='#f0f2f5', fg='#595959',
                                  font=('Microsoft YaHei', 8),
                                  relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(fill=tk.X, pady=(5, 0))

    def set_controller(self, controller):  
        """绑定控制器（由外部调用，建立视图与控制器的通信）"""  
        self.controller = controller  

    def on_query_click(self, stat_type=None):  
        """触发统计查询（点击"生成图表"按钮后执行）
        
        Args:
            stat_type: 可选的统计类型标识，如果为None则从下拉框获取
        """  
        if not self.controller:  
            messagebox.showwarning("操作提示", "统计控制器未初始化，请重启系统后重试")  
            return  

        try:
            # 如果未传入统计类型，则从下拉框获取
            if stat_type is None:
                selected_val = self.stat_type_var.get()
                
                # 映射显示名称到标识符
                stat_mapping = {
                    "居民总数": "resident_total",
                    "按楼栋居民分布": "resident_building",  
                    "报修单状态分布": "repair_status",
                    "近30天公告发布趋势": "announcement_trend",
                    "报修量TOP3楼栋": "repair_top3_building"
                }
                
                stat_type = stat_mapping.get(selected_val, "resident_total")
                display_name = selected_val
            else:
                # 如果是传入的统计类型，需要反向查找显示名称
                display_name = "未知维度"
                for name, value in stat_mapping.items():
                    if value == stat_type:
                        display_name = name
                        break
            
            # 禁用按钮防止重复点击
            self.query_btn.config(state=tk.DISABLED)
            self.refresh_btn.config(state=tk.DISABLED)
            self.status_bar.config(text="正在生成图表...")
            
            # 调用控制器获取统计数据
            stat_data = self.controller.get_statistic_data(stat_type)
            
            # 根据维度绘制对应图表
            self.draw_chart(stat_type, stat_data)
            
            # 恢复按钮状态
            self.query_btn.config(state=tk.NORMAL)
            self.refresh_btn.config(state=tk.NORMAL)
            self.status_bar.config(text=f"图表生成成功: {display_name}")
            
        except Exception as e:  
            # 捕获异常并提示
            self.query_btn.config(state=tk.NORMAL)
            self.refresh_btn.config(state=tk.NORMAL)
            self.status_bar.config(text="图表生成失败")
            messagebox.showerror("生成失败", f"图表生成出错：{str(e)}\n建议排查：1. 数据库是否有数据；2. 前序 CRUD 函数是否正常")

    def _refresh_chart(self):
        """刷新图表 - 直接调用on_query_click"""
        
        selected_val = "居民总数"
        self.stat_type_var.set(selected_val)
        
        # 调用on_query_click，它会从下拉框获取统计类型
        self.on_query_click()

    def _clear_chart_completely(self):
        """彻底清理图表所有元素 - 使用最彻底的方法"""
        try:
            # 删除当前坐标轴
            self.fig.delaxes(self.ax)
            
            # 创建全新的坐标轴
            self.ax = self.fig.add_subplot(111)
            
            # 设置默认样式
            self.ax.set_facecolor('#f8f9fa')
            self.fig.patch.set_facecolor('#ffffff')
            
            # 设置坐标轴边框
            for spine in self.ax.spines.values():
                spine.set_edgecolor('#d9d9d9')
                spine.set_linewidth(1)
            
            # 强制更新画布
            self.canvas.draw_idle()
            
        except Exception as e:
            print(f"清理图表时出错: {e}")
            import traceback
            traceback.print_exc()

    def draw_chart(self, stat_type: str, data: any):  
        """根据统计维度绘制对应图表（柱状图/饼图/折线图）"""  
        # 清空原有图表
        self.ax.clear()

        # 设置图表背景色
        self.ax.set_facecolor('#f8f9fa')
        self.fig.patch.set_facecolor('#ffffff')

        # 设置图表总标题
        title_mapping = {
            "resident_total": "社区登记居民总数统计",
            "resident_building": "按楼栋居民分布统计",
            "repair_status": "报修单状态分布统计",
            "announcement_trend": "近30天公告发布趋势统计",
            "repair_top3_building": "报修量TOP3楼栋统计"
        }
        
        chart_title = title_mapping.get(stat_type, "智慧社区数据统计")
        self.fig.suptitle(chart_title, fontsize=14, fontweight="bold", y=0.98)

        # 1. 居民总数（单值柱状图）
        if stat_type == "resident_total":  
            self.current_chart_type = stat_type
            self._clear_chart_completely()

            # 绘制蓝色柱状图
            bars = self.ax.bar(['社区登记居民总数'], [data], color="#1890ff", width=0.6, alpha=0.8)  
            self.ax.set_ylabel("居民数量（人）", fontsize=11)  

            # 在柱子顶部添加数值标签
            for bar in bars:  
                height = bar.get_height()  
                self.ax.text(  
                    bar.get_x() + bar.get_width()/2,
                    height + 0.3,
                    str(int(height)),
                    ha="center", va="bottom", fontsize=12, fontweight="bold",
                    color="#1890ff"
                )  

            # 调整 Y 轴范围
            self.ax.set_ylim(0, data + 2)  
            self.ax.tick_params(axis="x", which="major", labelsize=0)  

        # 2. 按楼栋居民分布（多柱子柱状图）
        elif stat_type == "resident_building":  
            self.current_chart_type = stat_type
            self._clear_chart_completely()

            buildings = list(data.keys())
            counts = list(data.values()) 

            # 绘制柱状图
            bars = self.ax.bar(buildings, counts, color="#1890ff", alpha=0.8, edgecolor="#1574c4")  
            self.ax.set_xlabel("楼栋", fontsize=11)  
            self.ax.set_ylabel("居民数量（人）", fontsize=11)  

            # 旋转 X 轴标签
            self.ax.tick_params(axis="x", rotation=45, labelsize=10)  

            # 添加数值标签
            for bar, count in zip(bars, counts):  
                self.ax.text(  
                    bar.get_x() + bar.get_width()/2,  
                    bar.get_height() + 0.2,  
                    str(count),  
                    ha="center", va="bottom", fontsize=10,
                    color="#1890ff"
                )  

            self.ax.set_ylim(bottom=0)  

        # 3. 报修单状态分布（饼图）
        elif stat_type == "repair_status":  
            self.current_chart_type = stat_type
            self._clear_chart_completely()

            # 过滤数量为 0 的状态
            valid_data = [(status, cnt) for status, cnt in data.items() if cnt > 0]  
            if not valid_data:  
                self.ax.text(0.5, 0.5, "暂无报修数据", ha="center", va="center", 
                           transform=self.ax.transAxes, fontsize=12, color="#666666")  
                self.canvas.draw()  
                return  
            statuses, counts = zip(*valid_data)  

            # 定义配色（使用系统主题色系）
            colors = ["#1890ff", "#52c41a", "#f5222d", "#fa8c16"]  

            # 绘制饼图
            wedges, texts, autotexts = self.ax.pie(  
                counts,  
                labels=statuses,  
                colors=colors[:len(statuses)],
                autopct="%1.1f%%",
                startangle=90,  
                textprops={"fontsize": 10}  
            )  

            # 美化占比标签
            for autotext in autotexts:  
                autotext.set_color("white")  
                autotext.set_fontweight("bold")  
                autotext.set_bbox(dict(boxstyle="round, pad=0.3", edgecolor="black", facecolor="none"))  

        # 4. 近 30 天公告发布趋势（折线图）
        elif stat_type == "announcement_trend": 
            self.current_chart_type = stat_type
            self._clear_chart_completely()

            dates = [datetime.strptime(item[0], "%Y-%m-%d") for item in data]
            counts = [item[1] for item in data]

            # 绘制折线图
            self.ax.plot(  
                dates, counts,  
                marker="o",  
                markersize=6,  
                linewidth=2,  
                color="#1890ff",  
                alpha=0.8,
                markerfacecolor="#ffffff",
                markeredgecolor="#1890ff"
            )  
            self.ax.set_xlabel("日期", fontsize=11)  
            self.ax.set_ylabel("公告发布数量（条）", fontsize=11)  

            # 设置 X 轴日期格式
            self.ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d"))  
            self.ax.xaxis.set_major_locator(mdates.DayLocator(interval=7))  
            plt.xticks(rotation=45, fontsize=9)  

            # 添加网格线
            self.ax.grid(True, alpha=0.3, linestyle="--", color="#d9d9d9")  
            self.ax.set_ylim(bottom=0)  

        # 5. 报修量 TOP3 楼栋（水平柱状图）
        elif stat_type == "repair_top3_building":  
            self.current_chart_type = stat_type
            self._clear_chart_completely()
            
            if not data:  
                self.ax.text(0.5, 0.5, "暂无报修数据", ha="center", va="center", 
                           transform=self.ax.transAxes, fontsize=12, color="#666666")  
                self.canvas.draw()  
                return  
            buildings = [item[0] for item in data]
            counts = [item[1] for item in data]

            # 绘制水平柱状图
            bars = self.ax.barh(buildings, counts, color="#1890ff", alpha=0.8, edgecolor="#1574c4")  
            self.ax.set_xlabel("报修数量（条）", fontsize=11)  
            self.ax.set_ylabel("楼栋（按报修量降序）", fontsize=11)  

            # 调整 Y 轴标签顺序
            self.ax.invert_yaxis()  

            # 添加数值标签
            for bar, count in zip(bars, counts):  
                self.ax.text(  
                    bar.get_width() + 0.1,
                    bar.get_y() + bar.get_height()/2,  
                    str(count),  
                    ha="left", va="center", fontsize=10, fontweight="bold",
                    color="#1890ff"
                )  

            self.ax.set_xlim(left=0)  

        # 设置图表边框颜色
        for spine in self.ax.spines.values():
            spine.set_edgecolor('#d9d9d9')
            spine.set_linewidth(1)

        # 刷新图表
        self.canvas.draw()  

# 测试：单独运行可视化视图
if __name__ == "__main__":  
    root = tk.Tk()  
    root.title("社区数据统计可视化测试")  
    root.geometry("1100x700")
    root.configure(bg='#f0f2f5')
    
    # 创建测试视图
    test_view = StatisticMainView(root)  
    test_view.pack(fill=tk.BOTH, expand=True)
    
    # 模拟数据（测试"按楼栋居民分布"图表）
    test_data = {"1 号楼": 12, "2 号楼": 9, "3 号楼": 7}
    
    # 设置控制器模拟
    class TestController:
        def get_statistic_data(self, stat_type):
            if stat_type == "resident_building":
                return test_data
            return {}
    
    test_view.set_controller(TestController())
    
    # 手动绘制图表
    test_view.draw_chart("resident_building", test_data)  
    root.mainloop()