# entity_recognizer.py
import re
from typing import List, Dict, Any
class CNCEntityRecognizer:
    def __init__(self):
        self.entity_patterns = {
            'ALARM_CODE': [
                r'ALM\s*\d+', r'PS\s*\d+', r'报警\s*\d+', r'警报\s*\d+'
            ],
            'SYSTEM_MODEL': [
                r'FANUC\s*[0-9A-Z]+', r'SIEMENS\s*[0-9]+[A-Z]*',
                r'三菱\s*[A-Z0-9]+', r'发那科\s*[0-9A-Z]+'
            ],
            'COMPONENT': [
                r'伺服电机', r'主轴电机', r'编码器', r'驱动器',
                r'电源模块', r'PLC', r'I/O模块', r'光栅尺'
            ],
            'SYMPTOM': [
                r'伺服电机振动', r'不转', r'振动', r'过热', r'死机',  # 新增精确匹配
                r'超程', r'精度差', r'爬行', r'异响'
            ],
            'PARAMETER': [
                r'参数\s*\d+', r'PRM\s*\d+', r'MD\s*\d+'
            ]
        }

    def extract_entities(self, text: str) -> List[Dict[str, Any]]:
        entities = []
        for entity_type, patterns in self.entity_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    entity = {
                        'text': match.group(),
                        'type': entity_type,
                        'start': match.start(),
                        'end': match.end(),
                        'normalized': self.normalize_entity(entity_type, match.group())
                    }
                    entities.append(entity)
        entities = self.merge_overlapping_entities(entities)
        entities = self.link_entities(entities)
        return entities

    def normalize_entity(self, entity_type: str, text: str) -> str:
        """关键修正：确保归一化值与数据库/模拟数据匹配"""
        if entity_type == 'ALARM_CODE':
            numbers = re.findall(r'\d+', text)
            return numbers[0] if numbers else text
        elif entity_type == 'SYSTEM_MODEL':
            system_map = {'发那科': 'FANUC', '西门子': 'SIEMENS'}
            for cn, en in system_map.items():
                if cn in text:
                    return text.replace(cn, en)
            return text.upper()
        elif entity_type == 'PARAMETER':
            # 修正：提取纯数字（数据库中param节点name是纯数字，如"1320"）
            numbers = re.findall(r'\d+', text)
            return numbers[0] if numbers else text.strip()
        elif entity_type == 'SYMPTOM':
            # 修正：保留完整名称（如"伺服电机振动"，而非简化为"振动"）
            return text.strip()
        else:
            return text.strip()

    def merge_overlapping_entities(self, entities: List[Dict]) -> List[Dict]:
        if not entities:
            return []
        entities.sort(key=lambda x: x['start'])
        merged = [entities[0]]
        for entity in entities[1:]:
            last = merged[-1]
            if entity['start'] <= last['end']:
                if entity['end'] > last['end']:
                    merged[-1] = entity
            else:
                merged.append(entity)
        return merged

    def link_entities(self, entities: List[Dict]) -> List[Dict]:
        for entity in entities:
            entity['linked_id'] = self.find_entity_in_kb(entity)
            entity['confidence'] = self.calculate_linking_confidence(entity)
        return entities

    def find_entity_in_kb(self, entity: Dict) -> str:
        entity_type = entity['type']
        normalized = entity['normalized']
        if entity_type == 'ALARM_CODE':
            return f"alarm_{normalized}"
        elif entity_type == 'SYSTEM_MODEL':
            return f"system_{normalized}"
        else:
            return f"{entity_type.lower()}_{hash(normalized) % 10000}"

    def calculate_linking_confidence(self, entity: Dict) -> float:
        base_confidences = {
            'ALARM_CODE': 0.9, 'SYSTEM_MODEL': 0.8, 'COMPONENT': 0.7,
            'SYMPTOM': 0.6, 'PARAMETER': 0.8
        }
        return base_confidences.get(entity['type'], 0.5)