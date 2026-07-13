# relation_extractor.py
import re
from collections import defaultdict
from typing import List, Dict, Any


class RelationExtractor:
    """关系提取器 - 中期状态（待完善）
    
    中期检查说明：
    【已完成】基于规则的关系提取基础框架
    【已完成】实体对关系检测规则
    【待实现】基于深度学习的关系抽取模型
    【待实现】关系置信度计算优化
    【待实现】复杂关系模式识别
    """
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
            ('SYMPTOM', 'ALARM_CODE'): 'triggers'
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
    """意图分析器 - 中期状态（待完善）
    
    中期检查说明：
    【已完成】基于规则的意图分析基础框架
    【已完成】关键词匹配与实体类型加权
    【待实现】基于机器学习的意图分类模型
    【待实现】多意图识别
    【待实现】意图置信度校准
    """
    def __init__(self):
        self.intent_patterns = {
            'alarm_code_query': [r'.*ALM\d+.*', r'.*报警.*代码.*', r'.*报警.*处理.*'],
            'fault_analysis': [r'.*振动.*', r'.*不转.*', r'.*故障.*', r'.*怎么办.*', r'.*什么原因.*', r'.*原因.*'],
            'parameter_query': [r'.*参数\d+.*', r'.*PRM.*', r'.*MD.*设置.*', r'.*参数.*多少.*'],
            'case_retrieval': [r'.*案例.*', r'.*例子.*', r'.*类似.*情况.*']
        }

    def analyze_intent(self, question: str, entities: List[Dict],
                       relations: List[Dict]) -> Dict[str, Any]:
        intent_scores = defaultdict(float)
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, question, re.IGNORECASE):
                    intent_scores[intent] += 0.3
        entity_types = [e['type'] for e in entities]
        if 'ALARM_CODE' in entity_types:
            intent_scores['alarm_code_query'] += 0.4
        if 'SYMPTOM' in entity_types:
            intent_scores['fault_analysis'] += 0.4
        if 'PARAMETER' in entity_types:
            intent_scores['parameter_query'] += 0.4

        if re.search(r'原因|为什么', question):
            intent_scores['fault_analysis'] += 0.5

        if re.search(r'刀具|磨损|断裂|损坏', question):
            intent_scores['fault_analysis'] += 0.4

        if re.match(r'^\d+$', question.strip()):
            intent_scores['parameter_query'] += 0.6

        if intent_scores:
            primary_intent = max(intent_scores.items(), key=lambda x: x[1])
            confidence = min(1.0, primary_intent[1])
        else:
            if re.search(r'报警|ALM|PS|alarm', question, re.IGNORECASE):
                primary_intent = ('alarm_code_query', 0.4)
            elif re.search(r'参数|parameter|PRM|MD', question, re.IGNORECASE):
                primary_intent = ('parameter_query', 0.4)
            elif re.search(r'故障|维修|修理|怎么办|原因|为什么|不工作|不能', question):
                primary_intent = ('fault_analysis', 0.4)
            elif re.search(r'案例|例子|类似', question):
                primary_intent = ('case_retrieval', 0.4)
            else:
                primary_intent = ('general_query', 0.5)
            confidence = primary_intent[1]
        return {
            'primary_intent': primary_intent[0],
            'confidence': confidence,
            'all_scores': dict(intent_scores)
        }
