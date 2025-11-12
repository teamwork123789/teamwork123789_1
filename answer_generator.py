# answer_generator.py
import re
from typing import List, Dict, Any
from collections import defaultdict
class AnswerGenerator:
    def __init__(self):
        self.answer_templates = {
            'alarm_code_query': """
报警代码 {alarm_code} 分析：
• 可能原因：{causes}
• 解决方案：{solutions}
• 相关组件：{components}
            """,
            'fault_analysis': """
故障现象 {symptom} 处理建议：
• 检查组件：{check_components}
• 处理步骤：{solution_steps}
            """,
            'parameter_query': """
参数 {param_name} 配置指南：
• 功能描述：{description}
• 推荐值：{recommended_value}
• 适用系统：{system}
• 关联组件：{components}
            """  # 新增参数查询模板
        }

    def generate_answer(self, query_info: Dict, original_question: str,
                        intent: Dict) -> Dict[str, Any]:
        mock_results = self.get_mock_results(query_info, intent)
        if not mock_results:
            return self.generate_no_answer_response(original_question)
        ranked_results = self.rank_results(mock_results, original_question)
        best_result = ranked_results[0]
        natural_answer = self.format_natural_answer(best_result, intent, original_question)
        structured_answer = self.format_structured_answer(best_result)
        return {
            'natural_answer': natural_answer,
            'structured_answer': structured_answer,
            'confidence': best_result.get('confidence', 0.8),
            'supporting_results': ranked_results[:3],
            'answer_type': intent['primary_intent']
        }

    def get_mock_results(self, query_info: Dict, intent: Dict) -> List[Dict]:
        """关键修正：补充fault_analysis和parameter_query的模拟数据"""
        query_type = query_info['query_type']
        parameters = query_info['parameters']

        # 1. 报警代码查询（原有逻辑）
        if query_type == 'alarm_code_query' and 'alarm_code' in parameters:
            return [{
                'alarm': {
                    'code': parameters['alarm_code'],
                    'description': '伺服驱动器未准备好',
                    'cause': '电源模块故障或驱动器内部报警',
                    'solution': '检查电源模块LED状态，确认VRDY信号正常',
                    'components': ['伺服驱动器', '电源模块']
                },
                'system': {'name': 'FANUC'},
                'confidence': 0.9
            }]

        # 2. 故障现象分析（新增）
        elif query_type == 'fault_analysis' and 'symptom' in parameters:
            symptom = parameters['symptom']
            symptom_data = {
                '伺服电机振动': [{
                    'symptom': {'name': '伺服电机振动', 'description': '电机运行时异常振动，伴随异响'},
                    'alarm': {'code': '411', 'description': '伺服电机过载'},
                    'solution': {
                        'steps': ['检查机械传动间隙（如滚珠丝杠）', '测量电机电流是否超额定值', '调整参数1320'],
                        'effectiveness': 0.85
                    },
                    'components': ['伺服电机', '滚珠丝杠', '编码器'],
                    'system': {'name': 'FANUC'},
                    'confidence': 0.85
                }],
                '振动': [{  # 兼容简化版参数
                    'symptom': {'name': '振动', 'description': '机械振动或电气干扰'},
                    'alarm': {'code': '410', 'description': '伺服系统不稳定'},
                    'solution': {
                        'steps': ['检查传动系统间隙', '确认伺服参数设置'],
                        'effectiveness': 0.8
                    },
                    'components': ['伺服电机', '驱动器'],
                    'confidence': 0.8
                }]
            }
            return symptom_data.get(symptom, [])

        # 3. 参数查询（新增）
        elif query_type == 'parameter_query' and 'param_name' in parameters:
            param_name = parameters['param_name']
            param_data = {
                '1320': [{
                    'parameter': {
                        'name': '1320',
                        'description': '伺服位置环增益（控制电机响应速度）'
                    },
                    'recommended_value': '轻载：1000-1500，重载：1500-2000（单位：1/s）',
                    'system': {'name': 'FANUC'},
                    'components': ['伺服系统', '伺服电机'],
                    'confidence': 0.9
                }],
                '1825': [{
                    'parameter': {
                        'name': '1825',
                        'description': '参考点偏移量（调整回零精度）'
                    },
                    'recommended_value': '5000-10000（单位：pulse）',
                    'system': {'name': 'FANUC'},
                    'components': ['回零系统'],
                    'confidence': 0.85
                }]
            }
            return param_data.get(param_name, [])

        return []

    def rank_results(self, results: List[Dict], question: str) -> List[Dict]:
        if len(results) <= 1:
            return results
        for result in results:
            relevance_score = self.calculate_relevance(result, question)
            confidence = result.get('confidence', 0.5)
            result['ranking_score'] = 0.7 * relevance_score + 0.3 * confidence
        return sorted(results, key=lambda x: x['ranking_score'], reverse=True)

    def calculate_relevance(self, result: Dict, question: str) -> float:
        question_keywords = set(re.findall(r'[\u4e00-\u9fa5a-zA-Z0-9]+', question.lower()))
        result_text = self.extract_text_from_result(result)
        result_keywords = set(re.findall(r'[\u4e00-\u9fa5a-zA-Z0-9]+', result_text.lower()))
        if not question_keywords:
            return 0.5
        overlap = len(question_keywords & result_keywords)
        return overlap / len(question_keywords)

    def extract_text_from_result(self, result: Dict) -> str:
        texts = []
        if 'alarm' in result:
            alarm = result['alarm']
            texts.extend([alarm.get('description', ''), alarm.get('cause', ''), alarm.get('solution', '')])
        if 'symptom' in result:
            symptom = result['symptom']
            texts.append(symptom.get('description', ''))
        if 'parameter' in result:
            param = result['parameter']
            texts.append(param.get('description', ''))
        return ' '.join(texts)

    def format_natural_answer(self, result: Dict, intent: Dict, question: str) -> str:
        """关键修正：支持多意图模板渲染"""
        template_type = intent['primary_intent']
        template = self.answer_templates.get(template_type, "针对您的问题'{question}'，建议：{details}")

        # 1. 报警代码查询
        if template_type == 'alarm_code_query' and 'alarm' in result:
            alarm = result['alarm']
            return template.format(
                alarm_code=alarm.get('code', '未知'),
                causes=alarm.get('cause', '需进一步检查'),
                solutions=alarm.get('solution', '请参考维修手册'),
                components=', '.join(alarm.get('components', []))
            )

        # 2. 故障现象分析
        elif template_type == 'fault_analysis' and 'symptom' in result:
            symptom = result['symptom']
            solution_steps = result.get('solution', {}).get('steps', [])
            check_components = result.get('components', [])
            return template.format(
                symptom=symptom.get('name', '未知故障'),
                check_components=', '.join(check_components),
                solution_steps='，'.join(solution_steps)
            )

        # 3. 参数查询
        elif template_type == 'parameter_query' and 'parameter' in result:
            param = result['parameter']
            return template.format(
                param_name=param.get('name', '未知参数'),
                description=param.get('description', '无'),
                recommended_value=result.get('recommended_value', '无'),
                system=result.get('system', {}).get('name', '通用'),
                components=', '.join(result.get('components', []))
            )

        else:
            return f"针对您的问题'{question}'，建议：{str(result)[:200]}..."

    def format_structured_answer(self, result: Dict) -> Dict[str, Any]:
        structured = {'summary': '', 'key_points': [], 'actions': []}
        if 'alarm' in result:
            alarm = result['alarm']
            structured.update({
                'summary': f"报警{alarm.get('code')}处理方案",
                'key_points': [f"原因: {alarm.get('cause')}", f"解决方案: {alarm.get('solution')}"],
                'actions': ['检查相关组件', '确认参数设置']
            })
        elif 'symptom' in result:
            symptom = result['symptom']
            structured.update({
                'summary': f"故障现象{symptom.get('name')}处理建议",
                'key_points': [f"关联报警: {result.get('alarm', {}).get('code')}",
                              f"处理步骤: {result.get('solution', {}).get('steps')}"],
                'actions': ['检查传动系统', '测量电机电流']
            })
        elif 'parameter' in result:
            param = result['parameter']
            structured.update({
                'summary': f"参数{param.get('name')}配置指南",
                'key_points': [f"功能: {param.get('description')}",
                              f"推荐值: {result.get('recommended_value')}"],
                'actions': ['参考机床手册调整', '测试调整效果']
            })
        return structured

    def generate_no_answer_response(self, question: str) -> Dict[str, Any]:
        return {
            'natural_answer': f"抱歉，没有找到关于'{question}'的精确信息。",
            'structured_answer': {'summary': '未找到匹配信息'},
            'confidence': 0.1,
            'supporting_results': [],
            'answer_type': 'no_answer'
        }