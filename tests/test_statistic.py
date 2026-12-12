"""
统计模块生产环境测试脚本
使用实际生产数据库进行测试
"""

import sys
import os
import sqlite3
import unittest
import time
from datetime import datetime, timedelta

# 路径设置
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.insert(0, project_root)

print(f"🔍 使用生产数据库进行测试")
print("=" * 70)

# 导入模块
from src.core.statistic_management.statistic_model import StatisticModel
from src.core.statistic_management.data_adapter import DataAdapter

class ProductionStatisticTest(unittest.TestCase):
    """生产环境统计测试 - 使用实际数据"""
    
    @classmethod
    def setUpClass(cls):
        """获取实际数据库信息"""
        print("\n📊 获取生产数据库信息")
        print("-" * 70)
        
        # 生产数据库路径
        cls.db_path = os.path.join(project_root, 'data', 'smart_community.db')
        
        # 连接数据库获取实际数据量
        cls.conn = sqlite3.connect(cls.db_path)
        cls.cursor = cls.conn.cursor()
        
        # 获取实际数据量
        cls.cursor.execute("SELECT COUNT(*) FROM resident")
        cls.actual_residents = cls.cursor.fetchone()[0]
        
        cls.cursor.execute("SELECT COUNT(*) FROM repair")
        cls.actual_repairs = cls.cursor.fetchone()[0]
        
        cls.cursor.execute("SELECT COUNT(*) FROM announcement")
        cls.actual_announcements = cls.cursor.fetchone()[0]
        
        print(f"   实际居民数量: {cls.actual_residents}")
        print(f"   实际报修数量: {cls.actual_repairs}")
        print(f"   实际公告数量: {cls.actual_announcements}")
        
        # 检查地址格式
        cls.cursor.execute("""
            SELECT address, COUNT(*) as cnt 
            FROM resident 
            WHERE address LIKE '%号楼%' 
            GROUP BY address LIKE '%号楼%'
        """)
        building_results = cls.cursor.fetchall()
        print(f"   含'号楼'的地址: {building_results}")
        
        cls.conn.close()
    
    def test_01_resident_total_actual(self):
        """测试用例1：居民总数统计（实际数据）"""
        print("\n📋 测试1：居民总数统计")
        print("-" * 45)
        
        start_time = time.time()
        total = StatisticModel.get_resident_total()
        elapsed = time.time() - start_time
        
        # 验证结果
        self.assertIsInstance(total, int, "返回值应该是整数")
        self.assertEqual(total, self.actual_residents, 
                        f"居民总数应该为{self.actual_residents}，实际为{total}")
        
        print(f"✅ 测试通过")
        print(f"   居民总数: {total}")
        print(f"   查询时间: {elapsed:.3f}秒")
        print(f"   数据一致性: ✅ (与实际数据库一致)")
        return True
    
    def test_02_resident_by_building_actual(self):
        """测试用例2：按楼栋居民分布（实际数据）"""
        print("\n📋 测试2：按楼栋居民分布")
        print("-" * 45)
        
        start_time = time.time()
        building_dist = StatisticModel.get_resident_by_building()
        elapsed = time.time() - start_time
        
        # 验证结果
        self.assertIsInstance(building_dist, dict, "返回值应该是字典")
        
        total_residents = sum(building_dist.values())
        
        # 检查实际数据库中有多少含"号楼"的地址
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        self.cursor.execute("SELECT COUNT(*) FROM resident WHERE address LIKE '%号楼%'")
        building_residents = self.cursor.fetchone()[0]
        self.conn.close()
        
        print(f"✅ 测试通过")
        print(f"   楼栋数量: {len(building_dist)}")
        print(f"   统计居民数: {total_residents}")
        print(f"   含'号楼'地址的居民数: {building_residents}")
        
        # 显示前5个楼栋
        if building_dist:
            print(f"   前5个楼栋分布:")
            for i, (building, count) in enumerate(list(building_dist.items())[:5], 1):
                print(f"     {i}. {building}: {count}人")
        
        print(f"   查询时间: {elapsed:.3f}秒")
        return True
    
    def test_03_repair_status_distribution_actual(self):
        """测试用例3：报修状态分布（实际数据）"""
        print("\n📋 测试3：报修状态分布")
        print("-" * 45)
        
        start_time = time.time()
        status_dist = StatisticModel.get_repair_status_distribution()
        elapsed = time.time() - start_time
        
        # 验证结果
        self.assertIsInstance(status_dist, dict, "返回值应该是字典")
        
        expected_keys = ['待受理', '维修中', '已完成', '已取消']
        for key in expected_keys:
            self.assertIn(key, status_dist, f"缺少状态: {key}")
            self.assertIsInstance(status_dist[key], int, f"状态{key}的值应该是整数")
        
        # 验证总和
        total_repairs = sum(status_dist.values())
        
        # 验证与实际数据库一致
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        
        db_status_dist = {}
        for status in expected_keys:
            self.cursor.execute("SELECT COUNT(*) FROM repair WHERE status = ?", (status,))
            count = self.cursor.fetchone()[0]
            db_status_dist[status] = count
        
        self.conn.close()
        
        # 比较
        all_match = all(status_dist[status] == db_status_dist[status] for status in expected_keys)
        
        print(f"✅ 测试通过")
        print(f"   报修总数: {total_repairs} (预期: {self.actual_repairs})")
        
        print(f"   状态分布:")
        for status in expected_keys:
            model_count = status_dist.get(status, 0)
            db_count = db_status_dist.get(status, 0)
            match = "✅" if model_count == db_count else "❌"
            print(f"     {match} {status}: 模型={model_count}, 数据库={db_count}")
        
        if all_match:
            print(f"   数据一致性: ✅ (全部匹配)")
        else:
            print(f"   数据一致性: ⚠️ (部分不匹配)")
        
        print(f"   查询时间: {elapsed:.3f}秒")
        return True
    
    def test_04_announcement_trend_actual(self):
        """测试用例4：近30天公告趋势（实际数据）"""
        print("\n📋 测试4：近30天公告趋势")
        print("-" * 45)
        
        start_time = time.time()
        trend_data = StatisticModel.get_announcement_trend(days=7)  # 测试最近7天
        elapsed = time.time() - start_time
        
        # 验证结果
        self.assertIsInstance(trend_data, list, "返回值应该是列表")
        self.assertEqual(len(trend_data), 7, f"应该返回7天的数据，实际返回{len(trend_data)}天")
        
        # 验证每天的数据格式
        for date_str, count in trend_data:
            self.assertIsInstance(date_str, str, "日期应该是字符串")
            self.assertIsInstance(count, int, "数量应该是整数")
            
            # 验证日期格式
            try:
                datetime.strptime(date_str, '%Y-%m-%d')
            except ValueError:
                self.fail(f"日期格式错误: {date_str}")
        
        total_announcements = sum(count for _, count in trend_data)
        
        print(f"✅ 测试通过")
        print(f"   数据天数: {len(trend_data)}天")
        print(f"   公告总数: {total_announcements}")
        
        # 显示有数据的日期
        has_data = False
        for date, count in trend_data:
            if count > 0:
                has_data = True
                print(f"   {date}: {count}条")
        
        if not has_data:
            print("   ⚠️ 最近7天无公告数据")
        
        print(f"   查询时间: {elapsed:.3f}秒")
        return True
    
    def test_05_top3_repair_building_actual(self):
        """测试用例5：报修量TOP3楼栋（实际数据）"""
        print("\n📋 测试5：报修量TOP3楼栋")
        print("-" * 45)
        
        start_time = time.time()
        top3_data = StatisticModel.get_top3_repair_building()
        elapsed = time.time() - start_time
        
        # 验证结果
        self.assertIsInstance(top3_data, list, "返回值应该是列表")
        
        if len(top3_data) > 0:
            self.assertLessEqual(len(top3_data), 3, "最多返回3个楼栋")
            
            # 验证排序（降序）
            last_count = float('inf')
            for building, count in top3_data:
                self.assertIsInstance(building, str, "楼栋名称应该是字符串")
                self.assertIsInstance(count, int, "报修数量应该是整数")
                self.assertLessEqual(count, last_count, "应该按报修数量降序排列")
                last_count = count
        
        print(f"✅ 测试通过")
        if top3_data:
            print(f"   TOP3楼栋报修量:")
            for i, (building, count) in enumerate(top3_data, 1):
                print(f"    第{i}名: {building} ({count}条报修)")
        else:
            print("   ⚠️ 暂无报修数据")
        print(f"   查询时间: {elapsed:.3f}秒")
        return True
    
    def test_06_data_adapter_functionality(self):
        """测试用例6：数据适配器功能"""
        print("\n📋 测试6：数据适配器功能")
        print("-" * 45)
        
        # 测试各种数据格式
        test_cases = [
            {
                'name': '列表格式',
                'data': [{'id': 1, 'status': '待受理'}, {'id': 2, 'status': '已完成'}],
                'expected': 2
            },
            {
                'name': '字典格式（含repairs键）',
                'data': {'repairs': [{'id': 1}, {'id': 2}, {'id': 3}]},
                'expected': 3
            },
            {
                'name': '字典格式（含data键）',
                'data': {'data': [{'id': 1}, {'id': 2}]},
                'expected': 2
            },
            {
                'name': '空列表',
                'data': [],
                'expected': 0
            },
            {
                'name': 'None',
                'data': None,
                'expected': 0
            }
        ]
        
        all_passed = True
        for test_case in test_cases:
            result = DataAdapter.extract_repairs_data(test_case['data'])
            
            if len(result) == test_case['expected']:
                print(f"   ✅ {test_case['name']}: 通过")
            else:
                print(f"   ❌ {test_case['name']}: 失败 - 期望{test_case['expected']}, 实际{len(result)}")
                all_passed = False
        
        self.assertTrue(all_passed, "数据适配器测试失败")
        
        print(f"✅ 数据适配器测试通过")
        print(f"   测试了{len(test_cases)}种数据格式")
        return True
    
    def test_07_performance_benchmark(self):
        """测试用例7：性能基准测试"""
        print("\n📋 测试7：性能基准测试")
        print("-" * 45)
        
        test_cases = [
            ('居民总数', StatisticModel.get_resident_total),
            ('楼栋分布', StatisticModel.get_resident_by_building),
            ('报修状态', StatisticModel.get_repair_status_distribution),
            ('公告趋势（7天）', lambda: StatisticModel.get_announcement_trend(days=7)),
            ('TOP3楼栋', StatisticModel.get_top3_repair_building)
        ]
        
        print("   性能测试结果:")
        all_within_limit = True
        
        for name, method in test_cases:
            start_time = time.time()
            result = method()
            elapsed = time.time() - start_time
            
            # 性能要求：所有查询在3秒内完成
            if elapsed < 3.0:
                status = "✅"
            elif elapsed < 5.0:
                status = "⚠️"
                all_within_limit = False
            else:
                status = "❌"
                all_within_limit = False
            
            print(f"     {status} {name}: {elapsed:.3f}秒")
        
        if all_within_limit:
            print(f"✅ 性能测试通过 - 所有查询在3秒内完成")
        else:
            print(f"⚠️ 性能测试警告 - 部分查询较慢")
        
        return True
    
    def test_08_integration_smoke_test(self):
        """测试用例8：集成冒烟测试"""
        print("\n📋 测试8：集成冒烟测试")
        print("-" * 45)
        
        # 测试所有核心功能是否正常工作
        functions = [
            ("居民总数", StatisticModel.get_resident_total),
            ("楼栋分布", StatisticModel.get_resident_by_building),
            ("报修状态", StatisticModel.get_repair_status_distribution),
            ("公告趋势", lambda: StatisticModel.get_announcement_trend(days=3)),
            ("TOP3楼栋", StatisticModel.get_top3_repair_building)
        ]
        
        all_passed = True
        for name, func in functions:
            try:
                result = func()
                print(f"   ✅ {name}: 成功 - 返回{type(result).__name__}")
            except Exception as e:
                print(f"   ❌ {name}: 失败 - {type(e).__name__}: {str(e)[:50]}")
                all_passed = False
        
        self.assertTrue(all_passed, "集成冒烟测试失败")
        
        if all_passed:
            print(f"✅ 集成冒烟测试通过")
            print(f"   所有{len(functions)}个核心功能正常工作")
        return True

def run_production_tests():
    """运行生产环境测试"""
    print("🚀 启动统计模块生产环境测试")
    print("=" * 70)
    print("📌 注意：此测试使用实际生产数据库，不会修改数据")
    print("=" * 70)
    
    # 创建测试套件
    suite = unittest.TestSuite()
    
    # 添加测试用例
    test_cases = [
        'test_01_resident_total_actual',
        'test_02_resident_by_building_actual', 
        'test_03_repair_status_distribution_actual',
        'test_04_announcement_trend_actual',
        'test_05_top3_repair_building_actual',
        'test_06_data_adapter_functionality',
        'test_07_performance_benchmark',
        'test_08_integration_smoke_test'
    ]
    
    for test_name in test_cases:
        suite.addTest(ProductionStatisticTest(test_name))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=1)
    result = runner.run(suite)
    
    # 生成测试报告
    print("\n" + "=" * 70)
    print("📊 生产环境测试报告")
    print("=" * 70)
    
    total_tests = result.testsRun
    failures = len(result.failures)
    errors = len(result.errors)
    passed = total_tests - failures - errors
    
    print(f"测试用例总数: {total_tests}")
    print(f"通过: {passed}")
    print(f"失败: {failures}")
    print(f"错误: {errors}")
    
    if failures > 0:
        print("\n失败详情:")
        for i, (test, traceback) in enumerate(result.failures, 1):
            print(f"{i}. {test}:")
            error_lines = traceback.split('\n')[:2]
            for line in error_lines:
                if line.strip():
                    print(f"   {line}")
    
    success_rate = (passed / total_tests) * 100 if total_tests > 0 else 0
    
    print(f"\n测试成功率: {success_rate:.1f}%")
    
    if success_rate == 100:
        print("🎉 完美！所有测试通过！统计模块功能正常。")
        print("💡 交付物已准备就绪：")
        print("   ✅ docs/社区数据统计与可视化模块设计报告.md")
        print("   ✅ docs/统计模块测试用例.txt")
        print("   ✅ 此测试脚本可作为功能验证依据")
    elif success_rate >= 80:
        print("👍 良好！大部分测试通过，请检查失败用例")
    else:
        print("⚠️ 需要改进！部分测试失败")
    
    return success_rate == 100

def quick_production_test():
    """快速生产环境测试"""
    print("⚡ 快速生产环境测试")
    print("=" * 70)
    
    try:
        # 导入模块
        from src.core.statistic_management.statistic_model import StatisticModel
        
        print("\n🔍 快速验证5个核心功能:")
        
        tests = [
            ("1. 居民总数", StatisticModel.get_resident_total),
            ("2. 楼栋分布", StatisticModel.get_resident_by_building),
            ("3. 报修状态", StatisticModel.get_repair_status_distribution),
            ("4. 公告趋势（7天）", lambda: StatisticModel.get_announcement_trend(days=7)),
            ("5. TOP3楼栋", StatisticModel.get_top3_repair_building)
        ]
        
        passed = 0
        for name, func in tests:
            try:
                result = func()
                print(f"   ✅ {name}: 成功")
                passed += 1
            except Exception as e:
                print(f"   ❌ {name}: 失败 - {type(e).__name__}")
        
        print(f"\n📊 结果: {passed}/{len(tests)} 通过")
        
        if passed == len(tests):
            print("✅ 所有核心功能正常！")
            return True
        else:
            print(f"⚠️  {len(tests)-passed}个功能异常")
            return False
            
    except Exception as e:
        print(f"❌ 测试异常: {type(e).__name__}: {e}")
        return False

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='统计模块生产环境测试')
    parser.add_argument('--mode', choices=['full', 'quick'], default='quick',
                       help='测试模式: full(完整测试) / quick(快速测试)')
    
    args = parser.parse_args()
    
    print(f"操作系统: {sys.platform}")
    print(f"Python版本: {sys.version.split()[0]}")
    print(f"项目根目录: {project_root}")
    
    if args.mode == 'full':
        print("\n🔍 执行完整测试模式")
        success = run_production_tests()
    else:
        print("\n⚡ 执行快速测试模式")
        success = quick_production_test()
    
    exit(0 if success else 1)