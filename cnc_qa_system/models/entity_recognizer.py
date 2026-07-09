# entity_recognizer.py
import re
from typing import List, Dict, Any

class CNCEntityRecognizer:
    """实体识别器 - 中期状态（待完善）
    
    中期检查说明：
    【已完成】基于规则的实体识别基础框架
    【已完成】报警代码、系统型号、组件、故障现象、参数识别规则
    【待实现】机器学习模型集成（BERT/NER）
    【待实现】实体消歧与链接优化
    【待实现】自定义词典扩展机制
    【待实现】识别准确率评估
    """
    def __init__(self):
        self.entity_patterns = {
            'ALARM_CODE': [
                r'ALM\s*\d+', r'PS\s*\d+', r'报警\s*\d+', r'警报\s*\d+'
            ],
            'SYSTEM_MODEL': [
                r'FANUC\s*[0-9A-Z]*', r'SIEMENS\s*[0-9]*[A-Z]*',
                r'三菱\s*[A-Z0-9]*', r'发那科\s*[0-9A-Z]*'
            ],
            'COMPONENT': [
                r'伺服电机', r'主轴电机', r'编码器', r'驱动器',
                r'电源模块', r'PLC', r'I/O模块', r'光栅尺', r'刀具', r'轴承'
            ],
            'SYMPTOM': [
                r'伺服电机振动', r'不转', r'振动', r'过热', r'死机',
                r'超程', r'精度差', r'爬行', r'异响',
                r'刀具磨损过快', r'刀具磨损', r'磨损过快',
                r'加工精度差', r'表面粗糙度差', r'尺寸不稳定',
                r'轴承震动', r'电机震动'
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

        if re.match(r'^\d+$', text.strip()) and not any(e['type'] == 'PARAMETER' for e in entities):
            entities.append({
                'text': text.strip(),
                'type': 'PARAMETER',
                'start': 0,
                'end': len(text.strip()),
                'normalized': text.strip()
            })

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
            numbers = re.findall(r'\d+', text)
            return numbers[0] if numbers else text.strip()
        elif entity_type == 'SYMPTOM':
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
