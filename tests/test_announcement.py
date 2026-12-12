import unittest
import sys
import os
from datetime import datetime, timedelta
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.core.announcement_management.announcement_model import Announcement
from src.core.exceptions import ValidationError

class TestAnnouncement(unittest.TestCase):
    """测试Announcement模型类（根据完整定义重写）"""
    
    def setUp(self):
        # 使用有效的身份证号
        self.valid_resident_id = '110101199001011392'
        self.valid_resident_id_2 = '320611199407170405'
        
        self.valid_announcement_data = {
            'title': '春节放假通知',
            'content': '春节期间社区服务中心放假安排...',
            'push_scope': 0,  # 全体居民
        }
    
    # ========== 功能性测试 ==========
    
    def test_create_valid_announcement_all_residents(self):
        """测试创建有效的公告（全体居民）"""
        announcement = Announcement(
            title=self.valid_announcement_data['title'],
            content=self.valid_announcement_data['content'],
            push_scope=self.valid_announcement_data['push_scope']
        )
        
        self.assertEqual(announcement.title, '春节放假通知')
        self.assertEqual(announcement.content, '春节期间社区服务中心放假安排...')
        self.assertEqual(announcement.push_scope, 0)
        self.assertEqual(announcement.related_ids, [])  # 全体居民时应该是空列表
        self.assertTrue(announcement.ann_no.startswith('ANN'))
        self.assertIsInstance(announcement.publish_time, datetime)
        return "✅ 测试通过：创建有效的全体居民公告"
    
    def test_create_valid_announcement_targeted(self):
        """测试创建有效的公告（定向居民）"""
        announcement = Announcement(
            title='定向通知',
            content='这是一个定向通知',
            push_scope=1,  # 定向居民
            related_ids=[self.valid_resident_id]  # 需要有效的身份证号
        )
        
        self.assertEqual(announcement.title, '定向通知')
        self.assertEqual(announcement.content, '这是一个定向通知')
        self.assertEqual(announcement.push_scope, 1)
        self.assertEqual(announcement.related_ids, [self.valid_resident_id])
        return "✅ 测试通过：创建有效的定向居民公告"
    
    def test_create_with_multiple_targeted_ids(self):
        """测试创建包含多个居民ID的定向公告"""
        announcement = Announcement(
            title='多居民通知',
            content='这是一个给多个居民的通知',
            push_scope=1,
            related_ids=[self.valid_resident_id, self.valid_resident_id_2]
        )
        
        self.assertEqual(len(announcement.related_ids), 2)
        self.assertIn(self.valid_resident_id, announcement.related_ids)
        self.assertIn(self.valid_resident_id_2, announcement.related_ids)
        return "✅ 测试通过：创建多居民ID定向公告"
    
    def test_create_with_minimal_params(self):
        """测试使用最少参数创建公告"""
        announcement = Announcement(
            title='简单通知',
            content='这是一个简单的通知内容'
        )
        
        self.assertEqual(announcement.title, '简单通知')
        self.assertEqual(announcement.content, '这是一个简单的通知内容')
        self.assertEqual(announcement.push_scope, 0)  # 默认值
        self.assertEqual(announcement.related_ids, [])  # 默认是空列表
        return "✅ 测试通过：最少参数创建公告"
    
    def test_to_dict_method(self):
        """测试to_dict方法"""
        announcement = Announcement(
            title='测试标题',
            content='测试内容',
            push_scope=0
        )
        announcement_dict = announcement.to_dict()
        
        self.assertIn('ann_no', announcement_dict)
        self.assertIn('title', announcement_dict)
        self.assertIn('content', announcement_dict)
        self.assertIn('push_scope', announcement_dict)
        self.assertIn('related_ids', announcement_dict)
        self.assertIn('publish_time', announcement_dict)
        return "✅ 测试通过：to_dict方法测试"
    
    # ========== 异常捕获测试 ==========
    
    def test_empty_title(self):
        """测试标题为空"""
        with self.assertRaises(ValueError) as context:
            Announcement(title='', content='内容')
        self.assertIn('公告标题不能为空', str(context.exception))
        return "✅ 测试通过：捕获标题为空异常"
    
    def test_title_too_long(self):
        """测试标题过长（50字限制）"""
        long_title = '很' * 51  # 51个字符
        with self.assertRaises(ValueError) as context:
            Announcement(title=long_title, content='内容')
        self.assertIn('50 字以内', str(context.exception))
        return "✅ 测试通过：捕获标题过长异常"
    
    def test_empty_content(self):
        """测试内容为空"""
        with self.assertRaises(ValueError) as context:
            Announcement(title='标题', content='')
        self.assertIn('公告内容不能为空', str(context.exception))
        return "✅ 测试通过：捕获内容为空异常"
    
    def test_content_too_long(self):
        """测试内容过长（500字限制）"""
        long_content = '内' * 501  # 501个字符
        with self.assertRaises(ValueError) as context:
            Announcement(title='标题', content=long_content)
        self.assertIn('500 字以内', str(context.exception))
        return "✅ 测试通过：捕获内容过长异常"
    
    def test_invalid_push_scope(self):
        """测试无效的推送范围"""
        with self.assertRaises(ValueError) as context:
            Announcement(title='标题', content='内容', push_scope=2)
        self.assertIn('推送范围仅支持两种类型', str(context.exception))
        return "✅ 测试通过：捕获无效推送范围异常"
    
    def test_targeted_without_ids(self):
        """测试定向居民但没有提供身份证号"""
        with self.assertRaises(ValueError) as context:
            Announcement(title='标题', content='内容', push_scope=1)
        self.assertIn('需指定至少 1 个居民的身份证号', str(context.exception))
        return "✅ 测试通过：捕获定向居民无ID异常"
    
    def test_targeted_with_invalid_id(self):
        """测试定向居民但身份证号无效"""
        with self.assertRaises(ValueError) as context:
            Announcement(
                title='标题', 
                content='内容', 
                push_scope=1,
                related_ids=['INVALID_ID']
            )
        self.assertIn('身份证号 [INVALID_ID] 不合法', str(context.exception))
        return "✅ 测试通过：捕获无效身份证号异常"
    
    def test_invalid_related_ids_type(self):
        """测试related_ids类型错误"""
        with self.assertRaises(TypeError) as context:
            Announcement(
                title='标题',
                content='内容',
                related_ids=123  # 数字，不是字符串或列表
            )
        self.assertIn('必须是字符串或列表', str(context.exception))
        return "✅ 测试通过：捕获related_ids类型错误异常"
    
    def test_invalid_publish_time_type(self):
        """测试publish_time类型错误"""
        with self.assertRaises(TypeError) as context:
            Announcement(
                title='标题',
                content='内容',
                publish_time=123  # 数字，不是datetime或字符串
            )
        self.assertIn('必须是 datetime 或字符串', str(context.exception))
        return "✅ 测试通过：捕获publish_time类型错误异常"
    
    # ========== 边界值测试 ==========
    
    def test_title_boundary_max_length(self):
        """测试标题边界值（最大长度50字）"""
        max_title = '测' * 50  # 50个字符
        announcement = Announcement(
            title=max_title,
            content='内容'
        )
        self.assertEqual(announcement.title, max_title)
        return "✅ 测试通过：标题最大长度边界测试"
    
    def test_title_boundary_min_length(self):
        """测试标题边界值（最小长度1字）"""
        min_title = '测'  # 1个字符
        announcement = Announcement(
            title=min_title,
            content='内容'
        )
        self.assertEqual(announcement.title, min_title)
        return "✅ 测试通过：标题最小长度边界测试"
    
    def test_content_boundary_max_length(self):
        """测试内容边界值（最大长度500字）"""
        max_content = '内' * 500  # 500个字符
        announcement = Announcement(
            title='测试',
            content=max_content
        )
        self.assertEqual(announcement.content, max_content)
        return "✅ 测试通过：内容最大长度边界测试"
    
    def test_content_boundary_min_length(self):
        """测试内容边界值（最小长度1字）"""
        min_content = '内'  # 1个字符
        announcement = Announcement(
            title='测试',
            content=min_content
        )
        self.assertEqual(announcement.content, min_content)
        return "✅ 测试通过：内容最小长度边界测试"
    
    def test_related_ids_various_formats(self):
        """测试related_ids的不同格式"""
        # 测试列表格式（多个ID）
        announcement1 = Announcement(
            title='测试1',
            content='内容',
            push_scope=1,
            related_ids=[self.valid_resident_id, self.valid_resident_id_2]
        )
        self.assertEqual(len(announcement1.related_ids), 2)
        
        # 测试字符串格式（单ID）
        announcement2 = Announcement(
            title='测试2',
            content='内容',
            push_scope=1,
            related_ids=self.valid_resident_id
        )
        self.assertEqual(announcement2.related_ids, [self.valid_resident_id])
        
        # 测试逗号分隔的字符串
        announcement3 = Announcement(
            title='测试3',
            content='内容',
            push_scope=1,
            related_ids=f'{self.valid_resident_id},{self.valid_resident_id_2}'
        )
        self.assertEqual(len(announcement3.related_ids), 2)
        
        # 测试包含空白字符的字符串
        announcement4 = Announcement(
            title='测试4',
            content='内容',
            push_scope=1,
            related_ids=f' {self.valid_resident_id} , {self.valid_resident_id_2} '
        )
        self.assertEqual(len(announcement4.related_ids), 2)
        
        # 测试空列表（全体居民）
        announcement5 = Announcement(
            title='测试5',
            content='内容',
            push_scope=0,
            related_ids=[]
        )
        self.assertEqual(announcement5.related_ids, [])
        
        # 测试None（转换为空列表）
        announcement6 = Announcement(
            title='测试6',
            content='内容',
            push_scope=0,
            related_ids=None
        )
        self.assertEqual(announcement6.related_ids, [])
        
        return "✅ 测试通过：related_ids格式测试"
    
    def test_push_scope_boundary(self):
        """测试推送范围边界值"""
        # 测试全体居民（0）
        announcement1 = Announcement(
            title='测试全体',
            content='内容',
            push_scope=0
        )
        self.assertEqual(announcement1.push_scope, 0)
        
        # 测试定向居民（1）
        announcement2 = Announcement(
            title='测试定向',
            content='内容',
            push_scope=1,
            related_ids=[self.valid_resident_id]
        )
        self.assertEqual(announcement2.push_scope, 1)
        
        return "✅ 测试通过：推送范围边界测试"
    
    def test_ann_no_generation(self):
        """测试公告编号生成"""
        announcement = Announcement(
            title='测试',
            content='内容'
        )
        # 验证生成的单号格式
        self.assertTrue(announcement.ann_no.startswith('ANN'))
        # ANN + 8位日期 + 6位序列 = 17位
        self.assertEqual(len(announcement.ann_no), 17)
        return "✅ 测试通过：公告编号生成测试"
    
    def test_custom_ann_no(self):
        """测试自定义公告编号"""
        custom_no = 'ANN20241216000123'
        announcement = Announcement(
            title='测试',
            content='内容',
            ann_no=custom_no
        )
        self.assertEqual(announcement.ann_no, custom_no)
        return "✅ 测试通过：自定义公告编号测试"
    
    def test_publish_time_various_formats(self):
        """测试publish_time的不同格式"""
        # 测试datetime对象
        now = datetime.now()
        announcement1 = Announcement(
            title='测试1',
            content='内容',
            publish_time=now
        )
        self.assertEqual(announcement1.publish_time, now)
        
        # 测试字符串格式（标准格式）
        time_str = '2024-12-16 10:00:00'
        announcement2 = Announcement(
            title='测试2',
            content='内容',
            publish_time=time_str
        )
        self.assertIsInstance(announcement2.publish_time, datetime)
        self.assertEqual(announcement2.publish_time.strftime('%Y-%m-%d %H:%M:%S'), time_str)
        
        # 测试ISO格式字符串
        iso_str = '2024-12-16T10:00:00'
        announcement3 = Announcement(
            title='测试3',
            content='内容',
            publish_time=iso_str
        )
        self.assertIsInstance(announcement3.publish_time, datetime)
        
        # 测试None（使用当前时间）
        announcement4 = Announcement(
            title='测试4',
            content='内容',
            publish_time=None
        )
        self.assertIsInstance(announcement4.publish_time, datetime)
        
        return "✅ 测试通过：publish_time格式测试"
    
    def test_whitespace_trimming(self):
        """测试空白字符修剪"""
        announcement = Announcement(
            title='  测试标题  ',
            content='  测试内容  ',
            push_scope=1,
            related_ids=['  ' + self.valid_resident_id + '  ']
        )
        
        self.assertEqual(announcement.title, '测试标题')  # 修剪后
        self.assertEqual(announcement.content, '测试内容')  # 修剪后
        self.assertEqual(announcement.related_ids, [self.valid_resident_id])  # 修剪后
        return "✅ 测试通过：空白字符修剪测试"

# 运行测试
if __name__ == '__main__':
    unittest.main(verbosity=2)