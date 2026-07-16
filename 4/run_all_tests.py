# run_all_tests.py - 运行李四负责模块的所有单元测试
import unittest
import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from test_answer_generator import TestAnswerGenerator
from test_dialogue_manager import TestDialogueState, TestDialogueManager
from test_knowledge_graph import TestKnowledgeGraphConnector


def create_test_suite():
    """创建测试套件"""
    suite = unittest.TestSuite()
    
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestAnswerGenerator))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestDialogueState))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestDialogueManager))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestKnowledgeGraphConnector))
    
    return suite


if __name__ == '__main__':
    print("=" * 60)
    print("运行李四负责模块的所有单元测试")
    print("=" * 60)
    
    suite = create_test_suite()
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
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
