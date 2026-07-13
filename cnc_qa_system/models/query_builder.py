# query_builder.py
from typing import Dict, List, Any

class CypherQueryBuilder:
    """Cypher查询构建器 - 中期状态（待完善）
    
    中期检查说明：
    【已完成】基础查询模板定义
    【已完成】参数提取与验证
    【待实现】复杂查询构建（多条件、路径查询）
    【待实现】查询优化与索引建议
    【待实现】查询缓存机制
    """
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

        if primary_intent == 'general_query' or primary_intent not in self.query_templates:
            if primary_intent == 'general_query':
                return {
                    'cypher_query': """
                    MATCH (n) 
                    WHERE toLower(n.name) CONTAINS toLower($search_term) 
                    OR toLower(n.description) CONTAINS toLower($search_term)
                    RETURN n 
                    LIMIT 10
                    """,
                    'parameters': {'search_term': entities[0]['normalized'] if entities else ''},
                    'query_type': primary_intent
                }
            else:
                return {
                    'cypher_query': None,
                    'parameters': {},
                    'query_type': primary_intent,
                    'error': 'Unsupported or general query type'
                }

        template = self.query_templates[primary_intent]
        parameters = self.extract_parameters(entities, intent)

        required_params = self._get_required_parameters(primary_intent)
        missing_params = [param for param in required_params if param not in parameters]

        if missing_params:
            return {
                'cypher_query': None,
                'parameters': parameters,
                'query_type': primary_intent,
                'error': f'Missing required parameters: {missing_params}'
            }

        optimized_query = self.optimize_query(template, parameters)
        return {
            'cypher_query': optimized_query,
            'parameters': parameters,
            'query_type': primary_intent,
            'optimized': True
        }

    def _get_required_parameters(self, query_type: str) -> List[str]:
        """获取指定查询类型所需的参数"""
        param_mapping = {
            'alarm_code_query': ['alarm_code'],
            'fault_analysis': ['symptom'],
            'parameter_query': ['param_name']
        }
        return param_mapping.get(query_type, [])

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
                parameters['param_name'] = entity['normalized']
        return parameters

    def optimize_query(self, query: str, parameters: Dict) -> str:
        """优化查询语句"""
        lines = [line.strip() for line in query.strip().split('\n') if line.strip()]
        return ' '.join(lines)
