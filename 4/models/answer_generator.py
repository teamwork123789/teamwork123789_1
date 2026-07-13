# answer_generator.py
import re
from typing import List, Dict, Any

from .knowledge_graph import KnowledgeGraphConnector


class AnswerGenerator:
    """答案生成器 - 中期状态（待完善）
    
    中期检查说明：
    【已完成】基础框架搭建
    【已完成】知识图谱连接
    【待实现】基于真实数据的答案生成
    【待实现】答案排序与置信度计算
    【待实现】自然语言模板优化
    """

    def __init__(self):
        self.kg_connector = KnowledgeGraphConnector(
            "bolt://127.0.0.1:7687",
            "neo4j",
            "password"
        )

        if self.kg_connector.driver:
            self.kg_connector.test_connection()
            self.kg_connector.get_database_stats()

        self.answer_templates = {
            'alarm_code_query': """
报警代码 {alarm_code} - {alarm_name} 分析：
• 故障现象：{phenomenon}
• 严重程度：{severity}
• 可能原因：{causes}
• 解决方案：{solutions}
• 相关类别：{category}
            """,
            'fault_analysis': """
故障现象 "{symptom}" 处理建议：
• 故障描述：{symptom_description}
• 相关报警：{related_alarms}
• 处理步骤：{solution_steps}
            """,
            'parameter_query': """
参数 {param_name} 配置指南：
• 功能描述：{description}
• 单位：{unit}
• 推荐值：{recommended_value}
• 操作步骤：{operation_steps}
• 适用系统：{system}
            """,
            'general_query': """
针对您的问题 "{question}"，我们理解您想了解：
• 问题类型：{query_type}
• 识别实体：{entities}
【中期状态】答案生成模块正在开发中。
            """
        }

    def generate_answer(self, query_info: Dict, original_question: str,
                        intent: Dict) -> Dict[str, Any]:
        """生成答案（中期状态）"""
        primary_intent = intent.get('primary_intent', 'unknown')
        
        return {
            'natural_answer': f"【中期开发中】答案生成模块正在完善中\n\n"
                             f"问题类型：{primary_intent}\n"
                             f"原始问题：{original_question}\n\n"
                             f"目前已识别问题意图，但答案生成算法和知识图谱查询结果处理逻辑仍在开发阶段。",
            'structured_answer': {
                'summary': '答案生成模块开发中',
                'status': 'in_progress',
                'intent_type': primary_intent,
                'next_steps': [
                    '完善知识图谱数据获取接口',
                    '实现答案排序与置信度计算',
                    '优化自然语言生成模板'
                ]
            },
            'confidence': 0.0,
            'supporting_results': [],
            'answer_type': primary_intent,
            'data_source': 'mock_data_midterm'
        }

    def generate_error_response(self, error_msg: str, question: str) -> Dict[str, Any]:
        """生成错误响应"""
        return {
            'natural_answer': f"抱歉，在处理您的问题'{question}'时发生了错误：{error_msg}",
            'structured_answer': {'summary': '查询错误'},
            'confidence': 0.0,
            'supporting_results': [],
            'answer_type': 'error'
        }

    def get_results_from_kg(self, query_info: Dict, intent: Dict) -> List[Dict]:
        """通过KnowledgeGraphConnector获取数据"""
        query_type = query_info['query_type']
        parameters = query_info['parameters']

        if query_type == 'alarm_code_query' and 'alarm_code' in parameters:
            alarm_code = parameters['alarm_code']
            records = self.kg_connector.get_alarm_data(alarm_code)
            return self._parse_alarm_records(records, alarm_code)

        elif query_type == 'fault_analysis' and 'symptom' in parameters:
            symptom = parameters['symptom']
            records = self.kg_connector.get_symptom_data(symptom)
            return self._parse_symptom_records(records)

        elif query_type == 'parameter_query' and 'param_name' in parameters:
            param_name = parameters['param_name']
            records = self.kg_connector.get_parameter_data(param_name)
            return self._parse_parameter_records(records)

        return []

    def _parse_alarm_records(self, records: List[Dict], alarm_code: str) -> List[Dict]:
        """解析报警查询结果"""
        results = []
        for record in records:
            alarm_data = record.get('a', {})
            causes = record.get('causes', [])
            solution_steps = record.get('solution_steps', [])

            flat_steps = []
            for steps in solution_steps:
                if isinstance(steps, list):
                    flat_steps.extend(steps)
                elif steps:
                    flat_steps.append(steps)

            results.append({
                'alarm': {
                    'code': alarm_data.get('code', alarm_code),
                    'name': alarm_data.get('name', '未知报警'),
                    'phenomenon': alarm_data.get('phenomenon', '无详细描述'),
                    'severity': alarm_data.get('severity', '未知')
                },
                'causes': causes if causes else ['需进一步检查确定'],
                'solution_steps': flat_steps[:5] if flat_steps else ['请参考维修手册'],
                'category': record.get('category', '通用'),
                'confidence': 0.9
            })
        return results

    def _parse_symptom_records(self, records: List[Dict]) -> List[Dict]:
        """解析故障现象查询结果"""
        results = []
        for record in records:
            symptom_data = record.get('s', {})
            related_alarms = record.get('related_alarms', [])
            solution_steps = record.get('solution_steps', [])

            flat_steps = []
            for steps in solution_steps:
                if isinstance(steps, list):
                    flat_steps.extend(steps)
                elif steps:
                    flat_steps.append(steps)

            alarm_list = []
            for alarm in related_alarms:
                if isinstance(alarm, dict):
                    alarm_list.append({
                        'code': alarm.get('code', ''),
                        'name': alarm.get('name', '')
                    })

            results.append({
                'symptom': {
                    'name': symptom_data.get('name', '未知故障'),
                    'description': symptom_data.get('description', '无详细描述')
                },
                'related_alarms': alarm_list,
                'solution_steps': flat_steps[:5] if flat_steps else ['请联系专业维修人员'],
                'confidence': symptom_data.get('confidence', 0.8)
            })
        return results

    def _parse_parameter_records(self, records: List[Dict]) -> List[Dict]:
        """解析参数查询结果"""
        results = []
        for record in records:
            param_data = record.get('p', {})
            solution = record.get('sol', {})
            systems = record.get('systems', [])

            operation_steps = solution.get('operation_steps', []) if solution else []
            if not operation_steps and solution.get('steps'):
                operation_steps = solution.get('steps', [])

            results.append({
                'parameter': {
                    'name': param_data.get('name', '未知参数'),
                    'description': param_data.get('description', '无功能描述'),
                    'unit': param_data.get('unit', '无单位')
                },
                'recommended_value': solution.get('recommended_value', '无推荐值') if solution else '无推荐值',
                'operation_steps': operation_steps if operation_steps else ['请参考参数手册'],
                'systems': systems,
                'confidence': 0.9
            })
        return results

    def format_natural_answer(self, result: Dict, intent: Dict, question: str) -> str:
        """根据查询结果生成自然语言回答"""
        template_type = intent['primary_intent']

        if template_type == 'alarm_code_query' and 'alarm' in result:
            alarm = result['alarm']
            causes = "；".join(result.get('causes', []))
            solutions = "；".join(result.get('solution_steps', []))
            return self.answer_templates['alarm_code_query'].format(
                alarm_code=alarm.get('code', '未知'),
                alarm_name=alarm.get('name', '未知报警'),
                phenomenon=alarm.get('phenomenon', '无详细描述'),
                severity=alarm.get('severity', '未知'),
                causes=causes if causes else '需现场检查确定',
                solutions=solutions if solutions else '请参考维修手册',
                category=result.get('category', '通用')
            )
        elif template_type == 'fault_analysis' and 'symptom' in result:
            symptom = result['symptom']
            related_alarms = "、".join([
                f"{alarm.get('code')}({alarm.get('name')})"
                for alarm in result.get('related_alarms', [])
                if alarm.get('code')
            ])
            solution_steps = "；".join(result.get('solution_steps', []))
            return self.answer_templates['fault_analysis'].format(
                symptom=symptom.get('name', '未知故障'),
                symptom_description=symptom.get('description', '无详细描述'),
                related_alarms=related_alarms if related_alarms else '无特定报警',
                solution_steps=solution_steps if solution_steps else '请联系专业维修人员'
            )
        elif template_type == 'parameter_query' and 'parameter' in result:
            param = result['parameter']
            operation_steps = "；".join(result.get('operation_steps', []))
            systems = "、".join(result.get('systems', []))
            return self.answer_templates['parameter_query'].format(
                param_name=param.get('name', '未知参数'),
                description=param.get('description', '无功能描述'),
                unit=param.get('unit', '无单位'),
                recommended_value=result.get('recommended_value', '无推荐值'),
                operation_steps=operation_steps if operation_steps else '请参考参数手册',
                system=systems if systems else '通用系统'
            )
        else:
            return f"针对您的问题'{question}'，建议：{str(result)[:200]}..."

    def format_structured_answer(self, result: Dict) -> Dict[str, Any]:
        """生成结构化回答"""
        structured = {'summary': '', 'key_points': [], 'actions': []}

        if 'alarm' in result:
            alarm = result['alarm']
            structured.update({
                'summary': f"报警{alarm.get('code')}处理方案",
                'key_points': [
                    f"报警名称: {alarm.get('name')}",
                    f"故障现象: {alarm.get('phenomenon')}",
                    f"严重程度: {alarm.get('severity')}",
                    f"可能原因: {'; '.join(result.get('causes', []))}"
                ],
                'actions': result.get('solution_steps', [])
            })
        elif 'symptom' in result:
            symptom = result['symptom']
            structured.update({
                'summary': f"故障现象{symptom.get('name')}处理建议",
                'key_points': [
                    f"故障描述: {symptom.get('description')}",
                    f"关联报警: {', '.join([a.get('code', '') for a in result.get('related_alarms', [])])}"
                ],
                'actions': result.get('solution_steps', [])
            })
        elif 'parameter' in result:
            param = result['parameter']
            structured.update({
                'summary': f"参数{param.get('name')}配置指南",
                'key_points': [
                    f"功能描述: {param.get('description')}",
                    f"推荐值: {result.get('recommended_value')}",
                    f"单位: {param.get('unit')}"
                ],
                'actions': result.get('operation_steps', [])
            })
        return structured

    def rank_results(self, results: List[Dict], question: str) -> List[Dict]:
        """对结果进行排序"""
        if len(results) <= 1:
            return results
        for result in results:
            relevance_score = self.calculate_relevance(result, question)
            confidence = result.get('confidence', 0.5)
            result['ranking_score'] = 0.7 * relevance_score + 0.3 * confidence
        return sorted(results, key=lambda x: x['ranking_score'], reverse=True)

    def calculate_relevance(self, result: Dict, question: str) -> float:
        """计算结果与问题的相关性"""
        question_keywords = set(re.findall(r'[\u4e00-\u9fa5a-zA-Z0-9]+', question.lower()))
        result_text = self.extract_text_from_result(result)
        result_keywords = set(re.findall(r'[\u4e00-\u9fa5a-zA-Z0-9]+', result_text.lower()))
        if not question_keywords:
            return 0.5
        overlap = len(question_keywords & result_keywords)
        return overlap / len(question_keywords)

    def extract_text_from_result(self, result: Dict) -> str:
        """从结果中提取文本"""
        texts = []
        if 'alarm' in result:
            alarm = result['alarm']
            texts.extend([
                alarm.get('name', ''),
                alarm.get('phenomenon', ''),
                ' '.join(result.get('causes', [])),
                ' '.join(result.get('solution_steps', []))
            ])
        if 'symptom' in result:
            symptom = result['symptom']
            texts.append(symptom.get('description', ''))
            texts.extend([alarm.get('name', '') for alarm in result.get('related_alarms', [])])
        if 'parameter' in result:
            param = result['parameter']
            texts.append(param.get('description', ''))
            texts.append(result.get('recommended_value', ''))
        return ' '.join(texts)

    def generate_no_answer_response(self, question: str) -> Dict[str, Any]:
        """生成无答案响应"""
        return {
            'natural_answer': f"抱歉，没有找到关于'{question}'的精确信息。",
            'structured_answer': {'summary': '未找到匹配信息'},
            'confidence': 0.1,
            'supporting_results': [],
            'answer_type': 'no_answer'
        }

    def close(self):
        """关闭数据库连接"""
        if hasattr(self, 'kg_connector'):
            self.kg_connector.close()
