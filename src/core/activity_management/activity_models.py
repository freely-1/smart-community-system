from datetime import datetime, date
from typing import Optional, List, Dict
import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))  # 从announcement_management向上三级到项目根目录
sys.path.insert(0, project_root)

from src.core.resident_management.resident_model import Resident
from src.core.resident_management.db_crud import get_resident_by_id_card
from src.core.activity_management.config_manager import ActivityConfigManager

class Activity:
    """社区活动模型：定义活动基础属性与状态规则"""
    # 合法活动状态（0-未开始：未开放报名；1-报名中：可报名；2-已结束：停止报名）
    LEGAL_STATUSES = [0, 1, 2]
    STATUS_DESC = {0: "未开始", 1: "报名中", 2: "已结束"}
    
    def __init__(
        self,
        name: str,
        activity_date: date,
        location: str,
        max_people: int,
        status: int = 0,
        activity_no: Optional[str] = None,
        description: Optional[str] = "",
        skip_date_validation: bool = False,
        signup_start_time: Optional[datetime] = None,
        activity_start_time: Optional[datetime] = None,
        activity_end_time: Optional[datetime] = None,
        created_time: Optional[datetime] = None,
        use_first_open_time: bool = False  # 新增：是否使用第一次打开时间
    ):
        # 1. 活动名称校验
        self.name = name.strip()
        if not self.name or len(self.name) > 50:
            raise ValueError("活动名称不能为空，且长度需≤50 字（含标点）")

        # 2. 活动日期校验
        self.activity_date = activity_date
        if not skip_date_validation and self.activity_date < date.today():
            raise ValueError(f"活动日期不可早于当前日期！当前日期：{date.today()}")

        # 3. 活动地点校验
        self.location = location.strip()
        if not self.location or len(self.location) > 30:
            raise ValueError("活动地点不能为空，且长度需≤30字（含标点）")

        # 4. 人数上限校验
        if not isinstance(max_people, int) or max_people < 5:
            raise ValueError("活动人数上限需为≥5的整数（如5人起办）")
        self.max_people = max_people

        # 5. 活动状态校验
        if status not in self.LEGAL_STATUSES:
            raise ValueError(f"活动状态仅支持{self.LEGAL_STATUSES}，对应含义：{self.STATUS_DESC}")
        self.status = status

        # 6. 活动编号生成
        self.activity_no = activity_no if activity_no else self._generate_activity_no()

        # 7. 活动描述处理
        self.description = description.strip()[:200]

        # 8. 时间设置
        self.signup_start_time = signup_start_time
        self.activity_start_time = activity_start_time
        self.activity_end_time = activity_end_time

        # 9. 创建时间处理
        if created_time is not None:
            # 如果明确提供了创建时间，使用该时间
            self.created_time = created_time
        elif use_first_open_time:
            # 使用第一次打开程序的时间
            config_manager = ActivityConfigManager()
            self.created_time = config_manager.get_first_open_time()
        else:
            # 默认使用当前时间
            self.created_time = datetime.now()

    def _generate_activity_no(self) -> str:
        """临时生成活动编号"""
        date_str = self.activity_date.strftime("%Y%m%d")
        return f'ACT{date_str}000001'

    def to_dict(self) -> Dict[str, any]:
        """转换为字典格式"""
        return {
            "activity_no": self.activity_no,
            "name": self.name,
            "activity_date": self.activity_date.strftime("%Y-%m-%d"),
            "location": self.location,
            "max_people": self.max_people,
            "status": self.status,
            "description": self.description,
            "signup_start_time": self.signup_start_time.strftime("%Y-%m-%d %H:%M:%S") if self.signup_start_time else None,
            "activity_start_time": self.activity_start_time.strftime("%Y-%m-%d %H:%M:%S") if self.activity_start_time else None,
            "activity_end_time": self.activity_end_time.strftime("%Y-%m-%d %H:%M:%S") if self.activity_end_time else None,
            "created_time": self.created_time.strftime("%Y-%m-%d %H:%M:%S") if self.created_time else None
        }

    @property
    def status_text(self) -> str:
        """返回状态中文描述"""
        return self.STATUS_DESC[self.status]

    @classmethod
    def from_db(cls, db_data: Dict[str, any]) -> 'Activity':
        """从数据库数据创建活动实例"""
        try:
            # 处理时间字段
            signup_start_time = None
            activity_start_time = None
            activity_end_time = None
            created_time = None
            
            # 处理日期字段
            activity_date = db_data["activity_date"]
            if isinstance(activity_date, str):
                activity_date = datetime.strptime(activity_date, "%Y-%m-%d").date()
            
            # 处理其他时间字段
            if db_data.get("signup_start_time"):
                signup_start_time_str = db_data["signup_start_time"]
                if isinstance(signup_start_time_str, str):
                    signup_start_time = datetime.strptime(signup_start_time_str, "%Y-%m-%d %H:%M:%S")
            
            if db_data.get("activity_start_time"):
                activity_start_time_str = db_data["activity_start_time"]
                if isinstance(activity_start_time_str, str):
                    activity_start_time = datetime.strptime(activity_start_time_str, "%Y-%m-%d %H:%M:%S")
            
            if db_data.get("activity_end_time"):
                activity_end_time_str = db_data["activity_end_time"]
                if isinstance(activity_end_time_str, str):
                    activity_end_time = datetime.strptime(activity_end_time_str, "%Y-%m-%d %H:%M:%S")
            
            # 处理创建时间 - 优先从数据库读取
            if db_data.get("created_time"):
                created_time_str = db_data["created_time"]
                if isinstance(created_time_str, str):
                    created_time = datetime.strptime(created_time_str, "%Y-%m-%d %H:%M:%S")
            
            # 如果数据库中没有创建时间，尝试从配置文件获取
            if created_time is None and db_data.get("activity_no"):
                config_manager = ActivityConfigManager()
                config_time = config_manager.get_activity_created_time(db_data["activity_no"])
                if config_time:
                    created_time = config_time
            
            return cls(
                name=db_data["name"],
                activity_date=activity_date,
                location=db_data["location"],
                max_people=db_data["max_people"],
                status=db_data["status"],
                activity_no=db_data["activity_no"],
                description=db_data.get("description", ""),
                skip_date_validation=True,
                signup_start_time=signup_start_time,
                activity_start_time=activity_start_time,
                activity_end_time=activity_end_time,
                created_time=created_time,
                use_first_open_time=(created_time is None)  # 如果没有创建时间，使用第一次打开时间
            )
        except Exception as e:
            print(f"从数据库创建活动实例失败: {e}, 数据: {db_data}")
            raise
    
class ActivitySignup:
    """活动报名模型：处理居民与活动的多对多关联，确保一人一活动仅报名一次"""

    def __init__(
        self,
        id_card: str,  #报名居民身份证号（关联居民表）
        activity_no: str,  #关联活动编号（关联活动表）
        signup_time: Optional[datetime] = None #报名时间（自动记录，不可手动修改）
    ):
        # 1. 居民身份校验：格式合法+系统已登记
        self.id_card = id_card.strip()
        try:
            # 复用 Resident 类的身份证号格式校验（如 18 位、校验位规则）
            Resident(name="临时校验", id_card=self.id_card, address="临时地址")
            # 验证居民是否在系统登记（避免无效报名）
            if not get_resident_by_id_card(self.id_card):
                raise ValueError(f"身份证号「{self.id_card}」未在系统登记，无法报名")
        except ValueError as e:
            raise ValueError(f"居民信息校验失败：{str(e)}") from e

        # 2. 活动编号格式校验：确保关联合法活动（后续 CRUD 函数验证活动存在性）
        self.activity_no = activity_no.strip()
        if not self.activity_no.startswith("ACT"):
            raise ValueError("活动编号格式错误！需以「ACT」开头")

        # 3. 报名时间：默认当前时间，确保报名记录可追溯
        self.signup_time = signup_time if signup_time else datetime.now()

    def to_dict(self) -> Dict[str, any]:
        """转换为字典格式：适配数据库存储（时间转字符串）""" 
        return {
            "id_card": self.id_card,
            "activity_no": self.activity_no,
            "signup_time": self.signup_time.strftime("%Y-%m-%d %H:%M:%S")
        }

# 模型测试：验证数据校验与转换功能（学员需运行此代码，确保无报错）
if __name__ == "__main__":
    try:
        # 测试 1：创建合法活动（中秋联欢会）
        test_activity = Activity(
            name="2024 社区中秋联欢会",
            activity_date=date(2024, 9, 17), # 中秋当天
            location="社区中心广场",
            max_people=50, # 场地容量 50 人
            status=1, # 开放报名
            description="活动含猜灯谜、吃月饼、节目表演，18:00 开始"
        )
        print("【测试 1：合法活动创建】成功！")
        print("活动信息：", test_activity.to_dict(), "\n")

        # 测试 2：创建合法报名（需确保身份证号在 resident 表存在）
        test_signup = ActivitySignup(
            id_card="110101199001011234", # 系统已登记居民 ID
            activity_no=test_activity.activity_no
        )
        print("【测试2：合法报名创建】成功！")
        print("报名信息：", test_signup.to_dict(), "\n")
        
        # 测试3：非法场景（活动日期早于当前）
        print("【测试3：非法活动日期】预期报错：")
        Activity(
            name="过期活动测试",
            activity_date=date(2024, 1, 1), # 早于当前日期
            location="测试场地",
            max_people=10
        )
    except ValueError as e:
        print(f"报错符合预期：{str(e)}")