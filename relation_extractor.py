# relation_extractor.py
import re
from typing import List, Dict, Any
from collections import defaultdict
class RelationExtractor:
    def extract_relations(self, question: str, entities: List[Dict]) -> List[Dict[str, Any]]:
        relations = []
        if len(entities) < 2:
            return relations
        for i, entity1 in enumerate(entities):
            for j, entity2 in enumerate(entities[i + 1:], i + 1):
                relation = self.detect_relation(question, entity1, entity2)
                if relation:
                    relations.append(relation)
        return relations

    def detect_relation(self, question: str, entity1: Dict, entity2: Dict) -> Dict[str, Any]:
        type_combination = (entity1['type'], entity2['type'])
        relation_rules = {
            ('ALARM_CODE', 'SYSTEM_MODEL'): 'belongs_to',
            ('ALARM_CODE', 'SYMPTOM'): 'causes',
            ('SYMPTOM', 'COMPONENT'): 'affects',
            ('ALARM_CODE', 'PARAMETER'): 'related_to',
            ('SYMPTOM', 'ALARM_CODE'): 'triggers'  # 新增：故障现象触发报警
        }
        relation_type = relation_rules.get(type_combination)
        if not relation_type:
            relation_type = relation_rules.get((entity2['type'], entity1['type']))
        if relation_type:
            return {
                'subject': entity1,
                'object': entity2,
                'type': relation_type,
                'confidence': 0.7
            }
        return None

class IntentAnalyzer:
    def __init__(self):
        self.intent_patterns = {
            'alarm_code_query': [r'.*ALM\d+.*', r'.*报警.*代码.*', r'.*报警.*处理.*'],
            'fault_analysis': [r'.*振动.*', r'.*不转.*', r'.*故障.*', r'.*怎么办.*', r'.*什么原因.*'],  # 强化故障意图
            'parameter_query': [r'.*参数\d+.*', r'.*PRM.*', r'.*MD.*设置.*', r'.*参数.*多少.*'],
            'case_retrieval': [r'.*案例.*', r'.*例子.*', r'.*类似.*情况.*']
        }

    def analyze_intent(self, question: str, entities: List[Dict],
                       relations: List[Dict]) -> Dict[str, Any]:
        intent_scores = defaultdict(float)
        # 基于关键词匹配
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, question, re.IGNORECASE):
                    intent_scores[intent] += 0.3
        # 基于实体类型加权
        entity_types = [e['type'] for e in entities]
        if 'ALARM_CODE' in entity_types:
            intent_scores['alarm_code_query'] += 0.4
        if 'SYMPTOM' in entity_types:
            intent_scores['fault_analysis'] += 0.4  # 故障实体加权
        if 'PARAMETER' in entity_types:
            intent_scores['parameter_query'] += 0.4  # 参数实体加权
        # 确定主意图
        if intent_scores:
            primary_intent = max(intent_scores.items(), key=lambda x: x[1])
            confidence = min(1.0, primary_intent[1])
        else:
            primary_intent = ('general_query', 0.0)
            confidence = 0.5
        return {
            'primary_intent': primary_intent[0],
            'confidence': confidence,
            'all_scores': dict(intent_scores)
        }