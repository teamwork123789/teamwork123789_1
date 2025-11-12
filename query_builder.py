# query_builder.py
import re
from typing import Dict, List, Any
class CypherQueryBuilder:
    def __init__(self):
        self.query_templates = {
            'alarm_code_query': """
            MATCH (alarm:Alarm)
            USING INDEX alarm:Alarm(code)
            WHERE alarm.code = $alarm_code
            OPTIONAL MATCH (alarm)-[:HAS_CAUSE]->(cause:Cause)
            OPTIONAL MATCH (alarm)-[:HAS_SOLUTION]->(solution:Solution)
            RETURN alarm, cause, solution
            LIMIT 10
            """,
            'fault_analysis': """
            MATCH (symptom:Symptom)
            USING INDEX symptom:Symptom(name)
            WHERE symptom.name = $symptom
            OPTIONAL MATCH (symptom)-[:RELATED_TO]->(alarm:Alarm)
            OPTIONAL MATCH (alarm)-[:HAS_SOLUTION]->(solution:Solution)
            RETURN symptom, alarm, solution
            LIMIT 5
            """,
            'parameter_query': """
            MATCH (param:Parameter)
            USING INDEX param:Parameter(name)
            WHERE param.name = $param_name
            OPTIONAL MATCH (param)-[:HAS_RECOMMENDATION]->(solution:Solution)
            RETURN param, solution
            LIMIT 3
            """
        }

    def build_query(self, intent: Dict, entities: List[Dict]) -> Dict[str, Any]:
        primary_intent = intent['primary_intent']
        template = self.query_templates.get(primary_intent, self.query_templates['alarm_code_query'])
        parameters = self.extract_parameters(entities, intent)
        optimized_query = self.optimize_query(template, parameters)
        return {
            'cypher_query': optimized_query,
            'parameters': parameters,
            'query_type': primary_intent,
            'optimized': True
        }

    def extract_parameters(self, entities: List[Dict], intent: Dict) -> Dict[str, Any]:
        parameters = {}
        for entity in entities:
            if entity['type'] == 'ALARM_CODE':
                parameters['alarm_code'] = entity['normalized']
            elif entity['type'] == 'SYSTEM_MODEL':
                parameters['system'] = entity['normalized']
            elif entity['type'] == 'SYMPTOM':
                parameters['symptom'] = entity['normalized']
            elif entity['type'] == 'PARAMETER':
                parameters['param_name'] = entity['normalized']  # 与归一化后的值匹配
        return parameters

    def optimize_query(self, query: str, parameters: Dict) -> str:
        """关键修正：不添加多余字符，避免语法错误"""
        return query  # 直接返回正确模板，无需修改