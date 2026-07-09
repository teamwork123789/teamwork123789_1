# test_query_builder.py
import unittest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.query_builder import CypherQueryBuilder


class TestCypherQueryBuilder(unittest.TestCase):
    """Cypher查询构建器单元测试"""

    def setUp(self):
        self.builder = CypherQueryBuilder()

    def test_alarm_code_query_build(self):
        """测试报警代码查询构建"""
        intent = {'primary_intent': 'alarm_code_query'}
        entities = [{'type': 'ALARM_CODE', 'normalized': '417'}]
        query = self.builder.build_query(intent, entities)
        
        self.assertIsNotNone(query.get('cypher_query'))
        self.assertIn('alarm_code', query.get('parameters', {}))
        self.assertEqual(query['query_type'], 'alarm_code_query')

    def test_fault_analysis_query_build(self):
        """测试故障分析查询构建"""
        intent = {'primary_intent': 'fault_analysis'}
        entities = [{'type': 'SYMPTOM', 'normalized': '伺服电机振动'}]
        query = self.builder.build_query(intent, entities)
        
        self.assertIsNotNone(query.get('cypher_query'))
        self.assertIn('symptom', query.get('parameters', {}))
        self.assertEqual(query['query_type'], 'fault_analysis')

    def test_parameter_query_build(self):
        """测试参数查询构建"""
        intent = {'primary_intent': 'parameter_query'}
        entities = [{'type': 'PARAMETER', 'normalized': '1320'}]
        query = self.builder.build_query(intent, entities)
        
        self.assertIsNotNone(query.get('cypher_query'))
        self.assertIn('param_name', query.get('parameters', {}))
        self.assertEqual(query['query_type'], 'parameter_query')

    def test_extract_parameters(self):
        """测试参数提取"""
        entities = [
            {'type': 'ALARM_CODE', 'normalized': '417'},
            {'type': 'SYSTEM_MODEL', 'normalized': 'FANUC'},
            {'type': 'SYMPTOM', 'normalized': '振动'},
            {'type': 'PARAMETER', 'normalized': '1320'}
        ]
        params = self.builder.extract_parameters(entities, {})
        
        self.assertIn('alarm_code', params)
        self.assertIn('system', params)
        self.assertIn('symptom', params)
        self.assertIn('param_name', params)

    def test_missing_parameters(self):
        """测试缺失参数"""
        intent = {'primary_intent': 'alarm_code_query'}
        entities = []
        query = self.builder.build_query(intent, entities)
        
        self.assertIn('error', query)
        self.assertIsNone(query.get('cypher_query'))

    def test_general_query(self):
        """测试通用查询"""
        intent = {'primary_intent': 'general_query'}
        entities = [{'type': 'COMPONENT', 'normalized': '伺服电机'}]
        query = self.builder.build_query(intent, entities)
        
        self.assertIsNotNone(query.get('cypher_query'))
        self.assertIn('search_term', query.get('parameters', {}))

    def test_unsupported_query_type(self):
        """测试不支持的查询类型"""
        intent = {'primary_intent': 'unsupported_type'}
        entities = []
        query = self.builder.build_query(intent, entities)
        
        self.assertIn('error', query)
        self.assertIsNone(query.get('cypher_query'))

    def test_query_optimization(self):
        """测试查询优化"""
        query = """
        MATCH (n)
        WHERE n.name = 'test'
        RETURN n
        """
        optimized = self.builder.optimize_query(query, {})
        
        self.assertNotIn('\n', optimized)
        self.assertNotIn('  ', optimized)

    def test_get_required_parameters(self):
        """测试获取必需参数"""
        alarm_params = self.builder._get_required_parameters('alarm_code_query')
        fault_params = self.builder._get_required_parameters('fault_analysis')
        param_params = self.builder._get_required_parameters('parameter_query')
        
        self.assertIn('alarm_code', alarm_params)
        self.assertIn('symptom', fault_params)
        self.assertIn('param_name', param_params)

    def test_query_templates_exist(self):
        """测试查询模板存在"""
        self.assertIn('alarm_code_query', self.builder.query_templates)
        self.assertIn('fault_analysis', self.builder.query_templates)
        self.assertIn('parameter_query', self.builder.query_templates)

    def test_alarm_code_in_query(self):
        """测试报警代码查询内容"""
        intent = {'primary_intent': 'alarm_code_query'}
        entities = [{'type': 'ALARM_CODE', 'normalized': '417'}]
        query = self.builder.build_query(intent, entities)
        
        cypher = query.get('cypher_query', '')
        self.assertIn('MATCH', cypher)
        self.assertIn('Alarm', cypher)
        self.assertIn('WHERE', cypher)

    def test_multiple_entities_parameters(self):
        """测试多个实体的参数提取"""
        entities = [
            {'type': 'ALARM_CODE', 'normalized': '417'},
            {'type': 'SYMPTOM', 'normalized': '振动'}
        ]
        params = self.builder.extract_parameters(entities, {})
        
        self.assertEqual(params['alarm_code'], '417')
        self.assertEqual(params['symptom'], '振动')


if __name__ == '__main__':
    unittest.main()
