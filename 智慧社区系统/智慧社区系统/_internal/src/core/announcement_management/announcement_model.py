# 单元六 任务 一：公告数据模型与数据库设计
# 1.1 公告类 (Announcement) 设计
# (src/core/announcement_management/announcement_model.py)
import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))  # 从announcement_management向上三级到项目根目录
sys.path.insert(0, project_root)

from datetime import datetime
from typing import Optional, List, Union
from src.core.exceptions import ValidationError
from src.core.resident_management.resident_model import Resident  # 复用单元二居民类
# ID 校验

class Announcement:
    """社区公告数据模型 (核心功能: 公告信息封装、参数校验、定向推送关联)
    关键字段说明:
    - push_scope: 推送范围 (0-全体居民，1-定向居民)
    - related_ids: 定向推送的居民身份证号列表 (仅 push_scope=1 时生效)
    - ann_no: 公告编号 (自动生成，格式: ANN+YYYYMMDD+6 位序号，确保唯一)
    """
    
    def __init__(
        self,
        title: str,
        content: str,
        push_scope: int = 0,
        related_ids: Optional[Union[List[str], str]] = None,
        ann_no: Optional[str] = None,
        publish_time: Optional[Union[datetime, str]] = None):

        # 1. 先初始化基本属性
        self.title = title.strip()
        if not self.title or len(self.title) > 50:
            raise ValueError("公告标题不能为空，且长度需控制在 50 字以内")

        self.content = content.strip()
        if not self.content or len(self.content) > 500:
            raise ValueError("公告内容不能为空，且长度需控制在 500 字以内 (含标点)")

        if push_scope not in [0, 1]:
            raise ValueError("推送范围仅支持两种类型: 0 (全体居民)、1 (定向居民)")
        self.push_scope = push_scope

        # 处理 related_ids
        if related_ids is None:
            self.related_ids = []
        elif isinstance(related_ids, str):
            # 如果是字符串，按逗号分割
            self.related_ids = [id_card.strip() for id_card in related_ids.split(',') if id_card.strip()]
        elif isinstance(related_ids, list):
            # 如果是列表，确保每个元素都是字符串
            self.related_ids = [str(id_card).strip() for id_card in related_ids if str(id_card).strip()]
        else:
            raise TypeError(f"related_ids 必须是字符串或列表，而不是 {type(related_ids)}")
    
        # 处理 publish_time
        if publish_time is None:
            self.publish_time = datetime.now()
        elif isinstance(publish_time, datetime):
            self.publish_time = publish_time
        elif isinstance(publish_time, str):
            # 尝试解析字符串
            try:
                self.publish_time = datetime.strptime(publish_time, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                # 尝试其他格式
                try:
                    self.publish_time = datetime.fromisoformat(publish_time.replace('Z', '+00:00'))
                except ValueError:
                    # 如果无法解析，使用当前时间
                    print(f"警告: 无法解析发布时间 '{publish_time}'，使用当前时间")
                    self.publish_time = datetime.now()
        else:
            raise TypeError(f"publish_time 必须是 datetime 或字符串，而不是 {type(publish_time)}")
    
        # 3. 最后设置 ann_no（因为它依赖 publish_time）
        self.ann_no = ann_no if ann_no else self._generate_ann_no()

        # 4. 定向居民ID 校验（放到最后，因为可能涉及其他属性）
        if self.push_scope == 1:
            if not self.related_ids:
                raise ValueError("选择‘定向居民’推送时，需指定至少 1 个居民的身份证号")
            for id_card in self.related_ids:
                try:
                    Resident(name="临时校验", id_card=id_card, address="临时地址")
                except ValidationError as e:
                    raise ValueError(f"居民身份证号 [{id_card}] 不合法: {str(e)}") from e

    def _generate_ann_no(self) -> str:
        """自动生成公告编号 (格式: ANN+YYYYMMDD+6 位序号)
        说明: 实际项目中需从数据库查询当日最大序号+1，此处简化为默认"000001"
        (后续 CRUD 函数中会优化为数据库获取，确保编号唯一)
        """
        date_str = self.publish_time.strftime("%Y%m%d")  # 格式: 20240701
        return f"ANN{date_str}000001"  # 示例: ANN20240701000001

    def to_dict(self) -> dict:
        """转换为字典格式 (用于数据库存储)
        关键处理: 定向居民 ID 列表转为逗号分隔字符串，适配 SQLite 文本字段存储
        """
        return {
            "ann_no": self.ann_no,
            "title": self.title,
            "content": self.content,
            "push_scope": self.push_scope,
            "related_ids": ",".join(self.related_ids) if self.related_ids else "",
            "publish_time": self.publish_time.strftime("%Y-%m-%d %H:%M:%S")
        }


# 测试用例: 验证公告模型功能 (学生需运行此代码，确保无报错)
if __name__ == "__main__":
    # 1. 测试 1: 创建全体推送公告 (最常用场景)
    all_ann = Announcement(
        title="社区消防演练通知",
        content="7 月 10 日 14:00 将在社区中心广场开展消防演练，请居民携带身份证参与"
    )
    print("【测试 1: 全体推送公告】创建成功:")
    print(all_ann.to_dict(), "\n")

    # 2. 测试 2: 创建定向推送公告 (指定 2 个合法居民ID)
    targeted_ann = Announcement(
        title="物业费催缴提醒 (二季度)",
        content="您 2024 年二季度物业费尚未缴纳，可通过社区 APP 或物业办公室缴费",
        push_scope=1,
        related_ids=["452225197103040052", "452225195706192515"]  # 需确保这两个ID在resident表中存在
    )
    print("【测试 2: 定向推送公告】创建成功:")
    print(targeted_ann.to_dict(), "\n")

    # 3. 测试 3: 非法场景 (定向推送未传ID，预期抛出错误)
    print("【测试 3: 非法场景-定向未传ID】")
    try:
        Announcement(
            title="非法测试公告",
            content="此公告应创建失败",
            push_scope=1  # 定向推送但未传 related_ids
        )
    except ValueError as e:
        print(f"【测试 3 结果】符合预期: {str(e)}")