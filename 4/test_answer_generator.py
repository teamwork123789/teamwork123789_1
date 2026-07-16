# test_answer_generator.py
import unittest
import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from models.answer_generator import AnswerGenerator


class TestAnswerGenerator(unittest.TestCase):
    """答案生成器单元测试"""

    def setUp(self):
        self.generator = AnswerGenerator()

    def test_generate_answer_returns_dict(self):
        """测试生成答案返回字典"""
        query_info = {'query_type': 'alarm_code_query', 'parameters': {'alarm_code': '417'}}
        intent = {'primary_intent': 'alarm_code_query'}
        result = self.generator.generate_answer(query_info, "报警417", intent)
        
        self.assertIsInstance(result, dict)
        self.assertIn('natural_answer', result)
        self.assertIn('structured_answer', result)
        self.assertIn('confidence', result)

    def test_answer_type_matches_intent(self):
        """测试答案类型匹配意图"""
        query_info = {'query_type': 'fault_analysis', 'parameters': {'symptom': '振动'}}
        intent = {'primary_intent': 'fault_analysis'}
        result = self.generator.generate_answer(query_info, "伺服电机振动", intent)
        
        self.assertEqual(result['answer_type'], 'fault_analysis')

    def test_confidence_range(self):
        """测试置信度范围"""
        query_info = {'query_type': 'alarm_code_query', 'parameters': {}}
        intent = {'primary_intent': 'alarm_code_query'}
        result = self.generator.generate_answer(query_info, "测试", intent)
        
        self.assertIsInstance(result['confidence'], float)

    def test_data_source_field(self):
        """测试数据来源字段"""
        query_info = {'query_type': 'alarm_code_query', 'parameters': {}}
        intent = {'primary_intent': 'alarm_code_query'}
        result = self.generator.generate_answer(query_info, "测试", intent)
        
        self.assertIn('data_source', result)

    def test_structured_answer_format(self):
        """测试结构化答案格式"""
        query_info = {'query_type': 'alarm_code_query', 'parameters': {}}
        intent = {'primary_intent': 'alarm_code_query'}
        result = self.generator.generate_answer(query_info, "测试", intent)
        
        structured = result['structured_answer']
        self.assertIn('summary', structured)
        self.assertIn('status', structured)

    def test_generate_error_response(self):
        """测试错误响应生成"""
        result = self.generator.generate_error_response("测试错误", "测试问题")
        
        self.assertIn('natural_answer', result)
        self.assertIn('查询错误', result['structured_answer']['summary'])
        self.assertEqual(result['confidence'], 0.0)

    def test_generate_no_answer_response(self):
        """测试无答案响应"""
        result = self.generator.generate_no_answer_response("未知问题")
        
        self.assertIn('natural_answer', result)
        self.assertIn('no_answer', result['answer_type'])
        self.assertLess(result['confidence'], 0.5)

    def test_answer_templates_exist(self):
        """测试答案模板存在"""
        self.assertIn('alarm_code_query', self.generator.answer_templates)
        self.assertIn('fault_analysis', self.generator.answer_templates)
        self.assertIn('parameter_query', self.generator.answer_templates)

    def test_format_natural_answer(self):
        """测试自然语言答案格式化"""
        result = {
            'alarm': {
                'code': '417',
                'name': '测试报警',
                'phenomenon': '过载',
                'severity': 'warning'
            },
            'causes': ['原因1'],
            'solution_steps': ['步骤1']
        }
        intent = {'primary_intent': 'alarm_code_query'}
        
        answer = self.generator.format_natural_answer(result, intent, "报警417")
        
        self.assertIsInstance(answer, str)
        self.assertIn('417', answer)


if __name__ == '__main__':
    unittest.main()
