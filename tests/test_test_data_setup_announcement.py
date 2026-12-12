import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.core.announcement_management.announcement_model import Announcement
from src.core.announcement_management.announcement_crud import add_announcement
from datetime import datetime, timedelta

def setup_test_data():
    """设置测试数据"""
    
    # 1. 全体公告（当天）
    ann1 = Announcement(
        title="当天全体公告测试",
        content="这是当天发布的全体公告",
        push_scope=0
    )
    add_announcement(ann1)
    
    # 2. 全体公告（4天前，可删除）
    ann2 = Announcement(
        title="可删除全体公告",
        content="这是4天前发布的公告，可被删除",
        push_scope=0,
        publish_time=datetime.now() - timedelta(days=4)
    )
    add_announcement(ann2)
    
    # 3. 定向公告
    ann3 = Announcement(
        title="定向公告测试",
        content="这是定向给特定居民的公告",
        push_scope=1,
        related_ids=["150624198706058347", "510322200501301524"]
    )
    add_announcement(ann3)
    
    print("测试数据设置完成")

if __name__ == "__main__":
    setup_test_data()