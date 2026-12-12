import unittest
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.core.resident_management.resident_model import Resident
from src.core.resident_management.db_crud import (
    add_resident,
    get_resident_by_id_card, 
    update_resident_address,
    delete_resident,
    search_resident,
    get_all_residents_simple,
    check_resident_exists
)
from src.core.resident_management.db_connection import initialize_database

class TestResidentCRUD(unittest.TestCase):
    """居民CRUD操作单元测试"""
    
    @classmethod
    def setUpClass(cls):
        """测试类初始化 - 只执行一次"""
        # 初始化数据库
        initialize_database()
        
        # 使用特殊的测试身份证号前缀，但保持18位格式
        cls.test_id_prefix = "22052119950301"  # 使用合法的前14位
        
        # 测试数据 - 使用合法的18位身份证号
        cls.test_resident = Resident(
            name="单元测试用户",
            id_card=cls.test_id_prefix + "7199",  # 18位：220521199503017199
            address="单元测试地址-初始"
        )
        cls.test_id_card = cls.test_resident.id_card
        
        # 备用测试数据
        cls.backup_resident = Resident(
            name="备用测试用户", 
            id_card=cls.test_id_prefix + "7113",  # 18位：220521199503017113
            address="备用测试地址"
        )
    
    def setUp(self):
        """每个测试方法前执行 - 准备测试环境"""
        # 只清理测试数据，不清理真实数据
        self._cleanup_test_data_only()
    
    def tearDown(self):
        """每个测试方法后执行 - 清理测试环境"""
        # 只清理测试数据，不清理真实数据
        self._cleanup_test_data_only()
    
    def _cleanup_test_data_only(self):
        """只清理测试数据，不碰真实数据"""
        test_residents = get_all_residents_simple()
        for resident in test_residents:
            # 只删除以测试前缀开头的测试数据
            if resident.id_card.startswith(self.test_id_prefix):
                try:
                    delete_resident(resident.id_card)
                    print(f"🧹 清理测试数据: {resident.name} ({resident.id_card})")
                except Exception as e:
                    print(f"⚠️ 清理测试数据失败: {e}")
    
    def _ensure_test_data_clean(self):
        """确保测试数据被清理"""
        residents_before = get_all_residents_simple()
        test_residents_before = [r for r in residents_before if r.id_card.startswith(self.test_id_prefix)]
        if test_residents_before:
            print(f"⚠️ 测试前发现 {len(test_residents_before)} 条测试数据，正在清理...")
            self._cleanup_test_data_only()
    
    def test_1_add_resident_success(self):
        """测试成功新增居民"""
        self._ensure_test_data_clean()
        
        resident_id = add_resident(self.test_resident)
        self.assertIsNotNone(resident_id)
        self.assertGreater(resident_id, 0)
        
        # 验证数据是否正确保存
        saved_resident = get_resident_by_id_card(self.test_id_card)
        self.assertIsNotNone(saved_resident)
        self.assertEqual(saved_resident.name, self.test_resident.name)
        self.assertEqual(saved_resident.address, self.test_resident.address)
    
    def test_2_add_resident_duplicate(self):
        """测试重复新增居民 - 应该抛出重复错误"""
        self._ensure_test_data_clean()
        
        # 第一次新增应该成功
        add_resident(self.test_resident)
        
        # 第二次新增应该失败
        with self.assertRaises(Exception) as context:
            add_resident(self.test_resident)
        
        self.assertIn("已存在", str(context.exception))
        self.assertIn(self.test_resident.id_card, str(context.exception))
    
    def test_3_get_resident_success(self):
        """测试成功查询居民"""
        self._ensure_test_data_clean()
        
        add_resident(self.test_resident)
        resident = get_resident_by_id_card(self.test_id_card)
        
        self.assertIsNotNone(resident)
        self.assertEqual(resident.name, self.test_resident.name)
        self.assertEqual(resident.address, self.test_resident.address)
        self.assertEqual(resident.id_card, self.test_resident.id_card)
    
    def test_4_get_resident_not_found(self):
        """测试查询不存在的居民"""
        # 使用肯定不会存在的身份证号（但格式合法）
        non_existent_id = "	220521199503018490"  # 合法的18位但不存在的号码
        resident = get_resident_by_id_card(non_existent_id)
        self.assertIsNone(resident)
    
    def test_5_update_resident_address_success(self):
        """测试成功更新居民住址"""
        self._ensure_test_data_clean()
        
        add_resident(self.test_resident)
        
        new_address = "单元测试地址-更新后"
        success = update_resident_address(self.test_id_card, new_address)
        
        self.assertTrue(success)
        
        # 验证更新结果
        updated_resident = get_resident_by_id_card(self.test_id_card)
        self.assertEqual(updated_resident.address, new_address)
    
    def test_6_update_resident_not_found(self):
        """测试更新不存在的居民"""
        non_existent_id = "	220521199503018490"  # 合法的18位但不存在的号码
        with self.assertRaises(Exception) as context:
            update_resident_address(non_existent_id, "新地址")
        
        self.assertIn("未找到", str(context.exception))
    
    def test_7_search_residents_success(self):
        """测试成功搜索居民"""
        self._ensure_test_data_clean()
        
        add_resident(self.test_resident)
        
        # 按姓名搜索
        results = search_resident("单元测试", "name")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].name, self.test_resident.name)
        
        # 按住址搜索
        results = search_resident("初始", "address")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].address, self.test_resident.address)
    
    def test_8_search_residents_no_results(self):
        """测试搜索无结果"""
        results = search_resident("不存在的关键字TEST", "name")
        self.assertEqual(len(results), 0)
    
    def test_9_delete_resident_success(self):
        """测试成功删除居民"""
        self._ensure_test_data_clean()
        
        add_resident(self.test_resident)
        
        # 删除前应该存在
        self.assertTrue(check_resident_exists(self.test_id_card))
        
        # 执行删除
        success = delete_resident(self.test_id_card)
        self.assertTrue(success)
        
        # 删除后应该不存在
        self.assertFalse(check_resident_exists(self.test_id_card))
    
    def test_10_delete_resident_not_found(self):
        """测试删除不存在的居民"""
        non_existent_id = "	220521199503018490"  # 合法的18位但不存在的号码
        with self.assertRaises(Exception) as context:
            delete_resident(non_existent_id)
        
        self.assertIn("未找到", str(context.exception))
    
    def test_11_validation_errors(self):
        """测试各种验证错误"""
        # 测试无效搜索字段
        with self.assertRaises(ValueError):
            search_resident("test", "invalid_field")
        
        # 测试空地址更新
        with self.assertRaises(ValueError):
            update_resident_address(self.test_id_card, "")
    
    def test_12_get_all_residents(self):
        """测试获取所有居民"""
        self._ensure_test_data_clean()
        
        # 获取初始居民数量（真实数据）
        initial_residents = get_all_residents_simple()
        initial_count = len(initial_residents)
        
        # 添加测试数据
        add_resident(self.test_resident)
        add_resident(self.backup_resident)
        
        # 获取所有居民
        all_residents = get_all_residents_simple()
        total_count = len(all_residents)
        
        # 应该比初始数量多2
        self.assertEqual(total_count, initial_count + 2)
        
        # 验证测试数据确实存在
        test_residents = [r for r in all_residents if r.id_card.startswith(self.test_id_prefix)]
        self.assertEqual(len(test_residents), 2)
        
        test_id_cards = {resident.id_card for resident in test_residents}
        expected_id_cards = {self.test_resident.id_card, self.backup_resident.id_card}
        self.assertEqual(test_id_cards, expected_id_cards)
    
    def test_13_get_residents_count(self):
        """测试获取居民数量"""
        self._ensure_test_data_clean()
        
        # 使用get_all_residents_simple来获取数量
        initial_residents = get_all_residents_simple()
        initial_count = len(initial_residents)
        
        # 添加一个测试居民
        add_resident(self.test_resident)
        new_residents = get_all_residents_simple()
        new_count = len(new_residents)
        
        self.assertEqual(new_count, initial_count + 1)
        
        # 验证新增的是测试数据
        test_residents = [r for r in new_residents if r.id_card.startswith(self.test_id_prefix)]
        self.assertEqual(len(test_residents), 1)
        self.assertEqual(test_residents[0].id_card, self.test_id_card)

class TestResidentCRUDIntegration(unittest.TestCase):
    """居民CRUD集成测试"""
    
    def setUp(self):
        """测试前清理"""
        self.test_id_prefix = "22052119950301"  # 与上面保持一致
        self._cleanup_test_data()
    
    def tearDown(self):
        """测试后清理"""
        self._cleanup_test_data()
    
    def _cleanup_test_data(self):
        """清理测试数据"""
        test_residents = get_all_residents_simple()
        for resident in test_residents:
            if resident.id_card.startswith(self.test_id_prefix):
                try:
                    delete_resident(resident.id_card)
                except:
                    pass
    
    def test_complete_workflow(self):
        """测试完整的工作流程"""
        test_resident = Resident(
            name="工作流测试用户",
            id_card=self.test_id_prefix + "1010",  # 18位：220521199503011010
            address="工作流测试地址"
        )
        
        try:
            # 1. 新增
            resident_id = add_resident(test_resident)
            self.assertGreater(resident_id, 0)
            
            # 2. 查询
            resident = get_resident_by_id_card(test_resident.id_card)
            self.assertIsNotNone(resident)
            
            # 3. 更新
            update_success = update_resident_address(
                test_resident.id_card, 
                "更新后的工作流地址"
            )
            self.assertTrue(update_success)
            
            # 4. 搜索
            results = search_resident("工作流", "name")
            self.assertEqual(len(results), 1)
            
            # 5. 删除
            delete_success = delete_resident(test_resident.id_card)
            self.assertTrue(delete_success)
            
            # 验证删除
            resident = get_resident_by_id_card(test_resident.id_card)
            self.assertIsNone(resident)
            
        finally:
            # 确保清理
            try:
                delete_resident(test_resident.id_card)
            except:
                pass

def run_tests():
    """运行测试并生成报告"""
    # 加载测试用例
    test_suite = unittest.TestLoader().loadTestsFromTestCase(TestResidentCRUD)
    integration_suite = unittest.TestLoader().loadTestsFromTestCase(TestResidentCRUDIntegration)
    
    # 合并测试套件
    complete_suite = unittest.TestSuite([test_suite, integration_suite])
    
    # 运行测试并生成文本报告
    report_path = "tests/unit3_db_test_report.txt"
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    
    with open(report_path, "w", encoding="utf-8") as report_file:
        runner = unittest.TextTestRunner(
            stream=report_file,
            verbosity=2,  # 详细输出
            descriptions=True,
            failfast=False
        )
        result = runner.run(complete_suite)
    
    # 同时在控制台输出简要结果
    print(f"\n测试完成！详细报告已保存到: {report_path}")
    print(f"运行测试: {result.testsRun}")
    print(f"失败: {len(result.failures)}")
    print(f"错误: {len(result.errors)}")
    print(f"通过: {result.testsRun - len(result.failures) - len(result.errors)}")
    
    # 输出失败的详细信息
    if result.failures:
        print("\n失败的测试:")
        for test, traceback in result.failures:
            print(f"  {test}: {traceback.splitlines()[-1]}")
    
    if result.errors:
        print("\n错误的测试:")
        for test, traceback in result.errors:
            print(f"  {test}: {traceback.splitlines()[-1]}")
    
    return result.wasSuccessful()

if __name__ == "__main__":
    # 在运行测试前显示警告
    print("⚠️  注意：测试将使用以 '220521199503017199' 开头的身份证号，不会影响真实数据")
    print("开始运行测试...\n")
    
    success = run_tests()
    exit(0 if success else 1)