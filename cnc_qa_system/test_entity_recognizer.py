# test_entity_recognizer.py
import unittest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.entity_recognizer import CNCEntityRecognizer


class TestCNCEntityRecognizer(unittest.TestCase):
    """实体识别器单元测试"""

    def setUp(self):
        self.recognizer = CNCEntityRecognizer()

    def test_alarm_code_recognition(self):
        """测试报警代码识别"""
        texts = [
            "报警417怎么处理",
            "ALM100是什么报警",
            "PS200报警"
        ]
        for text in texts:
            entities = self.recognizer.extract_entities(text)
            alarm_codes = [e for e in entities if e['type'] == 'ALARM_CODE']
            self.assertGreater(len(alarm_codes), 0)
            for entity in alarm_codes:
                self.assertEqual(entity['type'], 'ALARM_CODE')
                self.assertIn('normalized', entity)

    def test_system_model_recognition(self):
        """测试系统型号识别"""
        texts = [
            "FANUC系统报警",
        ]
        for text in texts:
            entities = self.recognizer.extract_entities(text)
            system_models = [e for e in entities if e['type'] == 'SYSTEM_MODEL']
            self.assertGreater(len(system_models), 0)

    def test_symptom_recognition(self):
        """测试故障现象识别"""
        texts = [
            "伺服电机振动",
            "主轴不转",
            "机床过热"
        ]
        for text in texts:
            entities = self.recognizer.extract_entities(text)
            symptoms = [e for e in entities if e['type'] == 'SYMPTOM']
            self.assertGreater(len(symptoms), 0)

    def test_component_recognition(self):
        """测试组件识别"""
        texts = [
            "伺服电机故障",
            "编码器损坏",
            "PLC报警"
        ]
        for text in texts:
            entities = self.recognizer.extract_entities(text)
            components = [e for e in entities if e['type'] == 'COMPONENT']
            self.assertGreater(len(components), 0)

    def test_parameter_recognition(self):
        """测试参数识别"""
        texts = [
            "参数1320",
            "PRM100设置",
            "MD200参数"
        ]
        for text in texts:
            entities = self.recognizer.extract_entities(text)
            params = [e for e in entities if e['type'] == 'PARAMETER']
            self.assertGreater(len(params), 0)

    def test_normalize_alarm_code(self):
        """测试报警代码归一化"""
        text = "ALM  417"
        normalized = self.recognizer.normalize_entity('ALARM_CODE', text)
        self.assertEqual(normalized, '417')

    def test_normalize_system_model(self):
        """测试系统型号归一化"""
        text = "发那科0i-MF"
        normalized = self.recognizer.normalize_entity('SYSTEM_MODEL', text)
        self.assertEqual(normalized, 'FANUC0i-MF')

    def test_normalize_parameter(self):
        """测试参数归一化"""
        text = "参数 1320"
        normalized = self.recognizer.normalize_entity('PARAMETER', text)
        self.assertEqual(normalized, '1320')

    def test_merge_overlapping_entities(self):
        """测试重叠实体合并"""
        entities = [
            {'text': 'ALM417', 'type': 'ALARM_CODE', 'start': 0, 'end': 6, 'normalized': '417'},
            {'text': '417', 'type': 'ALARM_CODE', 'start': 3, 'end': 6, 'normalized': '417'}
        ]
        merged = self.recognizer.merge_overlapping_entities(entities)
        self.assertLessEqual(len(merged), len(entities))

    def test_link_entities(self):
        """测试实体链接"""
        entities = [
            {'text': 'ALM417', 'type': 'ALARM_CODE', 'start': 0, 'end': 6, 'normalized': '417'}
        ]
        linked = self.recognizer.link_entities(entities)
        self.assertIn('linked_id', linked[0])
        self.assertIn('confidence', linked[0])

    def test_calculate_linking_confidence(self):
        """测试链接置信度计算"""
        alarm_entity = {'type': 'ALARM_CODE'}
        component_entity = {'type': 'COMPONENT'}
        
        alarm_conf = self.recognizer.calculate_linking_confidence(alarm_entity)
        component_conf = self.recognizer.calculate_linking_confidence(component_entity)
        
        self.assertGreater(alarm_conf, component_conf)

    def test_numeric_input_as_parameter(self):
        """测试纯数字作为参数"""
        text = "1320"
        entities = self.recognizer.extract_entities(text)
        params = [e for e in entities if e['type'] == 'PARAMETER']
        self.assertGreater(len(params), 0)

    def test_empty_text(self):
        """测试空文本"""
        entities = self.recognizer.extract_entities("")
        self.assertEqual(len(entities), 0)

    def test_multiple_entities(self):
        """测试多个实体识别"""
        text = "FANUC系统报警ALM417，伺服电机振动"
        entities = self.recognizer.extract_entities(text)
        self.assertGreater(len(entities), 1)


if __name__ == '__main__':
    unittest.main()
