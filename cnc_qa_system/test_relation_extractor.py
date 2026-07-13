# test_relation_extractor.py
import unittest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.relation_extractor import RelationExtractor, IntentAnalyzer


class TestRelationExtractor(unittest.TestCase):
    """关系提取器单元测试"""

    def setUp(self):
        self.extractor = RelationExtractor()
        self.entity1 = {'text': 'ALM417', 'type': 'ALARM_CODE', 'normalized': '417'}
        self.entity2 = {'text': '伺服电机振动', 'type': 'SYMPTOM', 'normalized': '伺服电机振动'}

    def test_extract_relations(self):
        """测试关系提取"""
        entities = [
            self.entity1,
            self.entity2
        ]
        relations = self.extractor.extract_relations("报警417导致伺服电机振动", entities)
        self.assertGreater(len(relations), 0)

    def test_detect_relation(self):
        """测试关系检测"""
        relation = self.extractor.detect_relation(
            "报警417导致伺服电机振动",
            self.entity1,
            self.entity2
        )
        self.assertIsNotNone(relation)
        self.assertEqual(relation['type'], 'causes')
        self.assertIn('confidence', relation)

    def test_alarm_symptom_relation(self):
        """测试报警-症状关系"""
        relation = self.extractor.detect_relation(
            "",
            self.entity1,
            self.entity2
        )
        self.assertEqual(relation['type'], 'causes')

    def test_single_entity_no_relation(self):
        """测试单个实体无关系"""
        entities = [self.entity1]
        relations = self.extractor.extract_relations("报警417", entities)
        self.assertEqual(len(relations), 0)

    def test_unknown_relation_type(self):
        """测试未知关系类型"""
        entity3 = {'text': 'FANUC', 'type': 'SYSTEM_MODEL', 'normalized': 'FANUC'}
        relation = self.extractor.detect_relation("", entity3, self.entity1)
        self.assertIsNotNone(relation)
        self.assertEqual(relation['type'], 'belongs_to')


class TestIntentAnalyzer(unittest.TestCase):
    """意图分析器单元测试"""

    def setUp(self):
        self.analyzer = IntentAnalyzer()

    def test_alarm_intent(self):
        """测试报警意图识别"""
        questions = [
            "报警417怎么处理",
            "ALM100是什么报警"
        ]
        for q in questions:
            intent = self.analyzer.analyze_intent(q, [], [])
            self.assertEqual(intent['primary_intent'], 'alarm_code_query')

    def test_fault_intent(self):
        """测试故障意图识别"""
        questions = [
            "伺服电机振动是什么原因",
            "机床不转了怎么办"
        ]
        for q in questions:
            intent = self.analyzer.analyze_intent(q, [], [])
            self.assertEqual(intent['primary_intent'], 'fault_analysis')

    def test_parameter_intent(self):
        """测试参数意图识别"""
        questions = [
            "参数1320怎么设置",
            "PRM100是什么参数"
        ]
        for q in questions:
            intent = self.analyzer.analyze_intent(q, [], [])
            self.assertEqual(intent['primary_intent'], 'parameter_query')

    def test_entity_based_intent(self):
        """测试基于实体的意图识别"""
        entities = [{'type': 'ALARM_CODE'}]
        intent = self.analyzer.analyze_intent("这个报警怎么处理", entities, [])
        self.assertEqual(intent['primary_intent'], 'alarm_code_query')
        self.assertGreater(intent['confidence'], 0.4)

    def test_symptom_entity_intent(self):
        """测试故障现象实体的意图识别"""
        entities = [{'type': 'SYMPTOM'}]
        intent = self.analyzer.analyze_intent("振动问题", entities, [])
        self.assertEqual(intent['primary_intent'], 'fault_analysis')

    def test_confidence_range(self):
        """测试置信度范围"""
        questions = [
            "报警417",
            "伺服电机振动",
            "参数1320"
        ]
        for q in questions:
            intent = self.analyzer.analyze_intent(q, [], [])
            self.assertGreaterEqual(intent['confidence'], 0)
            self.assertLessEqual(intent['confidence'], 1.0)

    def test_all_scores(self):
        """测试所有意图分数"""
        intent = self.analyzer.analyze_intent("报警417怎么处理", [], [])
        self.assertIn('all_scores', intent)
        self.assertIsInstance(intent['all_scores'], dict)

    def test_reason_keyword(self):
        """测试原因关键词"""
        intent = self.analyzer.analyze_intent("为什么会报警417", [], [])
        self.assertEqual(intent['primary_intent'], 'fault_analysis')
        self.assertGreater(intent['confidence'], 0.4)

    def test_tool_keyword(self):
        """测试刀具关键词"""
        intent = self.analyzer.analyze_intent("刀具磨损怎么办", [], [])
        self.assertEqual(intent['primary_intent'], 'fault_analysis')

    def test_numeric_input_intent(self):
        """测试纯数字输入意图"""
        intent = self.analyzer.analyze_intent("1320", [], [])
        self.assertEqual(intent['primary_intent'], 'parameter_query')
        self.assertGreater(intent['confidence'], 0.5)


if __name__ == '__main__':
    unittest.main()
