# test_question_classifier.py
import unittest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.question_classifier import QuestionClassifier


class TestQuestionClassifier(unittest.TestCase):
    """问题分类器单元测试"""

    def setUp(self):
        self.classifier = QuestionClassifier()

    def test_alarm_code_query_classification(self):
        """测试报警代码查询分类"""
        questions = [
            "报警417怎么处理",
            "ALM100是什么报警",
            "PS200报警如何解决"
        ]
        for q in questions:
            result = self.classifier.classify(q)
            self.assertEqual(result['category'], 'alarm_code_query')
            self.assertGreater(result['confidence'], 0)

    def test_fault_analysis_classification(self):
        """测试故障分析分类"""
        questions = [
            "伺服电机振动是什么原因",
            "机床不转了怎么办",
            "主轴过热怎么维修"
        ]
        for q in questions:
            result = self.classifier.classify(q)
            self.assertEqual(result['category'], 'fault_analysis')
            self.assertGreater(result['confidence'], 0)

    def test_parameter_query_classification(self):
        """测试参数查询分类"""
        questions = [
            "参数1320怎么设置",
            "PRM100是什么",
            "MD参数如何调整"
        ]
        for q in questions:
            result = self.classifier.classify(q)
            self.assertEqual(result['category'], 'parameter_query')
            self.assertGreater(result['confidence'], 0)

    def test_case_retrieval_classification(self):
        """测试案例检索分类"""
        questions = [
            "案例分析一下",
            "类似故障案例"
        ]
        for q in questions:
            result = self.classifier.classify(q)
            self.assertIn(result['category'], ['case_retrieval', 'fault_analysis'])
            self.assertGreater(result['confidence'], 0)

    def test_preprocess(self):
        """测试文本预处理"""
        text = "报警417怎么处理？"
        result = self.classifier.preprocess(text)
        self.assertIn('cleaned_text', result)
        self.assertIn('tokens', result)
        self.assertIn('keywords', result)
        self.assertIsInstance(result['tokens'], list)

    def test_extract_keywords(self):
        """测试关键词提取"""
        text = "报警417和伺服电机振动"
        keywords = self.classifier.extract_keywords(text)
        self.assertIn('alarm_code', keywords)
        self.assertIn('symptom', keywords)

    def test_confidence_range(self):
        """测试置信度范围"""
        questions = [
            "报警417怎么处理",
            "伺服电机振动",
            "参数1320"
        ]
        for q in questions:
            result = self.classifier.classify(q)
            self.assertGreaterEqual(result['confidence'], 0)
            self.assertLessEqual(result['confidence'], 1.0)

    def test_empty_question(self):
        """测试空问题"""
        result = self.classifier.classify("")
        self.assertIn(result['category'], self.classifier.categories)
        self.assertGreater(result['confidence'], 0)

    def test_numeric_input(self):
        """测试纯数字输入"""
        result = self.classifier.classify("417")
        self.assertEqual(result['category'], 'parameter_query')


if __name__ == '__main__':
    unittest.main()
