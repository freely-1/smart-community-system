
"""
测试运行器 - 运行所有模型测试并保存结果
"""
import unittest
import json
import sys
import os
from datetime import datetime

def run_all_tests():
    """运行所有测试并保存结果"""
    
    # 创建测试套件
    test_suite = unittest.TestSuite()
    
    # 添加各个测试模块
    test_modules = [
        'test_resident',
        'test_repair',
        'test_announcement'
    ]
    
    test_results = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'total_tests': 0,
        'passed': 0,
        'failed': 0,
        'errors': 0,
        'details': []
    }
    
    # 运行每个测试模块
    for module_name in test_modules:
        try:
            # 动态导入测试模块
            module = __import__(module_name)
            
            # 使用TestLoader加载测试用例
            loader = unittest.TestLoader()
            suite = loader.loadTestsFromModule(module)
            
            # 创建测试运行器
            runner = unittest.TextTestRunner(verbosity=2, resultclass=unittest.TextTestResult)
            
            # 运行测试
            print(f"\n{'='*60}")
            print(f"运行 {module_name} 测试")
            print('='*60)
            result = runner.run(suite)
            
            # 收集结果
            test_results['total_tests'] += result.testsRun
            test_results['passed'] += result.testsRun - len(result.failures) - len(result.errors)
            test_results['failed'] += len(result.failures)
            test_results['errors'] += len(result.errors)
            
            # 记录详细信息
            for test, traceback in result.failures:
                test_results['details'].append({
                    'module': module_name,
                    'test': str(test),
                    'status': 'FAILED',
                    'error': traceback
                })
            
            for test, traceback in result.errors:
                test_results['details'].append({
                    'module': module_name,
                    'test': str(test),
                    'status': 'ERROR',
                    'error': traceback
                })
                
        except Exception as e:
            print(f"❌ 运行 {module_name} 时出错: {e}")
    
    # 打印汇总信息
    print(f"\n{'='*60}")
    print("测试汇总")
    print('='*60)
    print(f"总测试数: {test_results['total_tests']}")
    print(f"通过: {test_results['passed']}")
    print(f"失败: {test_results['failed']}")
    print(f"错误: {test_results['errors']}")
    
    # 保存结果到JSON文件
    save_test_results(test_results)
    
    return test_results

def save_test_results(results):
    """保存测试结果到文件"""
    filename = f"test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    # 确保results目录存在
    os.makedirs('test_results', exist_ok=True)
    
    filepath = os.path.join('test_results', filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ 测试结果已保存到: {filepath}")
    
    # 同时保存到latest.json（便于查看最新结果）
    latest_path = os.path.join('test_results', 'latest.json')
    with open(latest_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    return filepath

def generate_html_report(results):
    """生成HTML测试报告（可选）"""
    html_template = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>模型测试报告 - {timestamp}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            .summary {{ background-color: #f5f5f5; padding: 15px; border-radius: 5px; }}
            .passed {{ color: green; }}
            .failed {{ color: red; }}
            .error {{ color: orange; }}
            .details {{ margin-top: 20px; }}
            table {{ border-collapse: collapse; width: 100%; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        <h1>社区管理系统模型测试报告</h1>
        <div class="summary">
            <h2>测试汇总</h2>
            <p>测试时间: {timestamp}</p>
            <p>总测试数: {total_tests}</p>
            <p class="passed">通过: {passed}</p>
            <p class="failed">失败: {failed}</p>
            <p class="error">错误: {errors}</p>
        </div>
        
        <div class="details">
            <h2>详细结果</h2>
            <table>
                <tr>
                    <th>模块</th>
                    <th>测试用例</th>
                    <th>状态</th>
                    <th>错误信息</th>
                </tr>
                {rows}
            </table>
        </div>
    </body>
    </html>
    """
    
    # 生成表格行
    rows = ""
    for detail in results['details']:
        status_class = detail['status'].lower()
        rows += f"""
        <tr>
            <td>{detail['module']}</td>
            <td>{detail['test']}</td>
            <td class="{status_class}">{detail['status']}</td>
            <td><pre>{detail['error'][:200]}...</pre></td>
        </tr>
        """
    
    html_content = html_template.format(
        timestamp=results['timestamp'],
        total_tests=results['total_tests'],
        passed=results['passed'],
        failed=results['failed'],
        errors=results['errors'],
        rows=rows
    )
    
    # 保存HTML报告
    filename = f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    filepath = os.path.join('test_results', filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"📊 HTML报告已生成: {filepath}")
    
    return filepath

if __name__ == '__main__':
    # 运行所有测试
    results = run_all_tests()
    
    # 生成HTML报告（可选）
    if results['details']:  # 如果有失败的测试，生成详细报告
        generate_html_report(results)
    
    # 根据测试结果返回适当的退出码
    if results['failed'] > 0 or results['errors'] > 0:
        sys.exit(1)  # 有失败或错误，退出码为1
    else:
        sys.exit(0)  # 全部通过，退出码为0