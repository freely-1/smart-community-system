import unittest
import sys
import os

# 导入项目核心模块
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.resident_management.resident_model import Resident, ValidationError

class TestResident(unittest.TestCase):
    """测试Resident模型类"""
    
    def setUp(self):
        """每个测试用例前的准备工作"""
        self.valid_resident_data = {
            'name': '张三',
            'id_card': '320611199407170405',  # 有效的身份证号
            'address': '北京市东城区XX小区1号楼101'
        }
    
    def tearDown(self):
        """每个测试用例后的清理工作"""
        pass
    
    # ========== 功能性测试 ==========
    
    def test_create_valid_resident(self):
        """测试创建有效的居民对象"""
        resident = Resident(
            name=self.valid_resident_data['name'],
            id_card=self.valid_resident_data['id_card'],
            address=self.valid_resident_data['address']
        )
        
        # 验证属性是否正确设置
        self.assertEqual(resident.name, '张三')
        self.assertEqual(resident.id_card, '320611199407170405')
        self.assertEqual(resident.address, '北京市东城区XX小区1号楼101')
        
        # 验证to_dict方法
        resident_dict = resident.to_dict()
        self.assertEqual(resident_dict['name'], '张三')
        self.assertEqual(resident_dict['id_card'], '320611199407170405')
        
        # 验证to_json方法
        import json
        json_str = resident.to_json()
        json_dict = json.loads(json_str)
        self.assertEqual(json_dict['name'], '张三')
        
        return "✅ 测试通过：创建有效的居民对象"
    
    def test_from_dict_method(self):
        """测试从字典创建居民对象"""
        resident = Resident.from_dict(self.valid_resident_data)
        self.assertIsInstance(resident, Resident)
        self.assertEqual(resident.name, '张三')
        return "✅ 测试通过：从字典创建居民对象"
    
    def test_from_json_method(self):
        """测试从JSON创建居民对象"""
        import json
        json_str = json.dumps(self.valid_resident_data, ensure_ascii=False)
        resident = Resident.from_json(json_str)
        self.assertIsInstance(resident, Resident)
        return "✅ 测试通过：从JSON创建居民对象"
    
    # ========== 异常捕获测试 ==========
    
    def test_invalid_name_empty(self):
        """测试姓名为空的情况"""
        with self.assertRaises(ValidationError) as context:
            Resident(name='', id_card='320611199407170405', address='北京市')
        self.assertIn('居民姓名不能为空', str(context.exception))
        return "✅ 测试通过：捕获姓名为空异常"
    
    def test_invalid_name_whitespace(self):
        """测试姓名只有空白字符的情况"""
        with self.assertRaises(ValidationError) as context:
            Resident(name='   ', id_card='320611199407170405', address='北京市')
        self.assertIn('居民姓名不能为空', str(context.exception))
        return "✅ 测试通过：捕获姓名空白字符异常"
    
    def test_invalid_id_card_length(self):
        """测试身份证号长度不正确"""
        # 测试17位
        with self.assertRaises(ValidationError) as context:
            Resident(name='张三', id_card='32061119940717040', address='北京市')
        # 测试19位
        with self.assertRaises(ValidationError) as context:
            Resident(name='张三', id_card='3206111994071704051', address='北京市')
        return "✅ 测试通过：捕获身份证号长度异常"
    
    def test_invalid_id_card_format(self):
        """测试身份证号格式不正确"""
        # 前17位包含字母
        with self.assertRaises(ValidationError) as context:
            Resident(name='张三', id_card='32061119940717040X', address='北京市')
        # 最后一位不是数字或X
        with self.assertRaises(ValidationError) as context:
            Resident(name='张三', id_card='32061119940717040Y', address='北京市')
        return "✅ 测试通过：捕获身份证号格式异常"
    
    def test_invalid_address_empty(self):
        """测试住址为空的情况"""
        with self.assertRaises(ValidationError) as context:
            Resident(name='张三', id_card='320611199407170405', address='')
        self.assertIn('居民住址不能为空', str(context.exception))
        return "✅ 测试通过：捕获住址为空异常"
    
    # ========== 边界值测试 ==========
    
    def test_name_boundary_max_length(self):
        """测试姓名边界值（最大长度）"""
        # 创建一个接近最大长度的名字（假设没有长度限制，这里测试正常情况）
        long_name = '张' * 10  # 10个字的名字
        resident = Resident(
            name=long_name,
            id_card='320611199407170405',
            address='北京市'
        )
        self.assertEqual(resident.name, long_name)
        return "✅ 测试通过：姓名边界值测试"
    
    def test_id_card_boundary_valid(self):
        """测试身份证号边界值（有效的各种情况）"""
        # 使用一个已知有效的身份证号进行测试
        valid_id = '110101199001011392'  # 一个1990年的有效身份证
        resident = Resident(name='测试人员', id_card=valid_id, address='北京市')
        self.assertEqual(resident.id_card, valid_id)
        return "✅ 测试通过：身份证号边界值测试"
    
    def test_address_whitespace_trimming(self):
        """测试住址的空白字符修剪"""
        resident = Resident(
            name='张三',
            id_card='320611199407170405',
            address='   北京市东城区   '
        )
        self.assertEqual(resident.address, '北京市东城区')
        return "✅ 测试通过：住址空白字符修剪测试"