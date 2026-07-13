# run_all_tests.py - 运行所有单元测试
import unittest
import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 导入所有测试模块
from test_question_classifier import TestQuestionClassifier
from test_entity_recognizer import TestCNCEntityRecognizer
from test_relation_extractor import TestRelationExtractor, TestIntentAnalyzer
from test_query_builder import TestCypherQueryBuilder


def create_test_suite():
    """创建测试套件"""
    suite = unittest.TestSuite()
    
    # 添加测试类
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestQuestionClassifier))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCNCEntityRecognizer))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestRelationExtractor))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestIntentAnalyzer))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestCypherQueryBuilder))
    
    return suite


if __name__ == '__main__':
    print("=" * 60)
    print("运行张三负责模块的所有单元测试")
    print("=" * 60)
    
    # 创建测试套件
    suite = create_test_suite()
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # 输出统计信息
    print("\n" + "=" * 60)
    print("测试统计")
    print("=" * 60)
    print(f"测试用例总数: {result.testsRun}")
    print(f"成功: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"失败: {len(result.failures)}")
    print(f"错误: {len(result.errors)}")
    
    if result.wasSuccessful():
        print("\n所有测试通过!")
    else:
        print("\n存在测试失败或错误")
        sys.exit(1)
