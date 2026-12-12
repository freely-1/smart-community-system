import unittest
import sys
import os
from datetime import datetime, timedelta

# 导入项目核心模块
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.core.repair_management.repair_model import Repair

class TestRepair(unittest.TestCase):
    """测试Repair模型类"""
    
    def setUp(self):
        self.valid_repair_data = {
            'id_card': '320611199407170405',
            'content': '卫生间漏水需要维修',
            'repair_no': 'REP20241216000001'
        }
    
    # ========== 功能性测试 ==========
    
    def test_create_valid_repair(self):
        """测试创建有效的报修单"""
        repair = Repair(
            id_card=self.valid_repair_data['id_card'],
            content=self.valid_repair_data['content'],
            repair_no=self.valid_repair_data['repair_no']
        )
        
        self.assertEqual(repair.id_card, '320611199407170405')
        self.assertEqual(repair.content, '卫生间漏水需要维修')
        self.assertEqual(repair.status, '待受理')  # 默认状态
        self.assertIsNotNone(repair.create_time)
        return "✅ 测试通过：创建有效的报修单"
    
    def test_status_transition_valid(self):
        """测试有效的状态转换"""
        repair = Repair(
            id_card='320611199407170405',
            content='测试'
        )
        
        # 待受理 → 维修中
        result = repair.update_status('维修中')
        self.assertTrue(result)
        self.assertEqual(repair.status, '维修中')
        
        # 维修中 → 已完成
        result = repair.update_status('已完成')
        self.assertTrue(result)
        self.assertEqual(repair.status, '已完成')
        
        return "✅ 测试通过：有效的状态转换"
    
    def test_to_dict_method(self):
        """测试to_dict方法"""
        repair = Repair(
            id_card='320611199407170405',
            content='测试'
        )
        repair_dict = repair.to_dict()
        
        self.assertIn('repair_no', repair_dict)
        self.assertIn('status', repair_dict)
        self.assertIn('create_time', repair_dict)
        return "✅ 测试通过：to_dict方法"
    
    # ========== 异常捕获测试 ==========
    
    def test_invalid_id_card(self):
        """测试无效的身份证号"""
        from src.core.exceptions import ValidationError
        
        # 应该捕获ValidationError
        with self.assertRaises(ValidationError) as context:
            Repair(id_card='123', content='测试')
        
        # 验证异常信息
        self.assertIn('不合法', str(context.exception))
        return "✅ 测试通过：捕获无效身份证号异常"
    
    def test_empty_content(self):
        """测试报修内容为空"""
        with self.assertRaises(ValueError) as context:
            Repair(id_card='320611199407170405', content='')
        self.assertIn('报修内容不能为空', str(context.exception))
        return "✅ 测试通过：捕获报修内容为空异常"
    
    def test_invalid_initial_status(self):
        """测试初始状态不合法"""
        with self.assertRaises(ValueError) as context:
            Repair(
                id_card='320611199407170405',
                content='测试',
                status='非法状态'
            )
        return "✅ 测试通过：捕获初始状态异常"
    
    # ========== 状态机边界测试 ==========
    
    def test_status_transition_invalid(self):
        """测试无效的状态转换"""
        repair = Repair(
            id_card='320611199407170405',
            content='测试',
            status='待受理'
        )
        
        # 待受理 → 已完成（不允许）
        result = repair.update_status('已完成')
        self.assertFalse(result)
        self.assertEqual(repair.status, '待受理')  # 状态不应改变
        
        # 待受理 → 已完成（不应改变）
        repair.status = '已完成'
        result = repair.update_status('维修中')
        self.assertFalse(result)
        self.assertEqual(repair.status, '已完成')
        
        return "✅ 测试通过：无效状态转换测试"
    
    def test_all_legal_statuses(self):
        """测试所有合法状态"""
        for status in Repair.LEGAL_STATUSES:
            repair = Repair(
                id_card='320611199407170405',
                content='测试',
                status=status
            )
            self.assertEqual(repair.status, status)
        return "✅ 测试通过：所有合法状态测试"
    
    def test_generate_repair_no(self):
        """测试报修单号生成"""
        repair = Repair(
            id_card='320611199407170405',
            content='测试'
        )
        # 验证生成的单号格式
        self.assertTrue(repair.repair_no.startswith('REP'))
        self.assertEqual(len(repair.repair_no), 17)  # REP + 8位日期 + 6位序列
        return "✅ 测试通过：报修单号生成测试"