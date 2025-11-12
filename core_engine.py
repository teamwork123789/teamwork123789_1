# core_engine.py
from knowledge_graph import KnowledgeGraphConnector
from question_classifier import QuestionClassifier
from entity_recognizer import CNCEntityRecognizer
from relation_extractor import RelationExtractor, IntentAnalyzer
from query_builder import CypherQueryBuilder
from answer_generator import AnswerGenerator
from dialogue_manager import DialogueManager
from typing import Dict, Any


class CNCQAEngine:
    """数控机床故障维修智能问答核心引擎（知识图谱版）"""

    def __init__(self, kg_uri: str = None, kg_username: str = None, kg_password: str = None):
        # 初始化知识图谱连接
        self.kg_connector = KnowledgeGraphConnector(kg_uri, kg_username, kg_password)
        self.kg_connector.connect()

        # 初始化所有核心组件
        self.question_classifier = QuestionClassifier()
        self.entity_recognizer = CNCEntityRecognizer()
        self.relation_extractor = RelationExtractor()
        self.intent_analyzer = IntentAnalyzer()
        self.query_builder = CypherQueryBuilder()
        self.answer_generator = AnswerGenerator()  # 修复：移除参数
        self.dialogue_manager = DialogueManager()

    def process_question(self, question: str, user_id: str = "default") -> Dict[str, Any]:
        """处理用户问题的完整流程"""
        try:
            # 1. 问句分类与预处理
            classification = self.question_classifier.classify(question)

            # 2. 实体识别与链接
            entities = self.entity_recognizer.extract_entities(question)

            # 3. 关系识别与意图分析
            relations = self.relation_extractor.extract_relations(question, entities)
            intent = self.intent_analyzer.analyze_intent(question, entities, relations)
            print(f"调试：问题'{question}'的意图为：{intent['primary_intent']}")  # 新增打印

            # 4. 图查询生成
            query = self.query_builder.build_query(intent, entities)

            # 5. 执行知识图谱查询
            kg_results = self.kg_connector.execute_query(
                query['cypher_query'],
                query['parameters']
            )

            # 6. 答案生成与排序 - 注意参数匹配
            answer = self.answer_generator.generate_answer(
                query, question, intent  # 注意参数顺序和名称
            )

            # 7. 多轮对话管理
            dialogue_context = self.dialogue_manager.update_dialogue(
                user_id, question, answer, intent
            )

            return {
                'question': question,
                'classification': classification,
                'entities': entities,
                'intent': intent,
                'query': query,
                'kg_results': kg_results,  # 包含知识图谱原始结果
                'answer': answer,
                'dialogue_context': dialogue_context,
                'success': True,
                'data_source': 'knowledge_graph'
            }

        except Exception as e:
            return self._generate_error_response(question, str(e))

    def _generate_error_response(self, question: str, error_msg: str) -> Dict[str, Any]:
        """生成错误响应"""
        return {
            'question': question,
            'error': error_msg,
            'answer': {
                'natural_answer': '系统处理问题时出现错误，请稍后重试或联系技术支持。',
                'structured_answer': {'error': error_msg},
                'confidence': 0.0
            },
            'success': False,
            'data_source': 'error'
        }

    def get_conversation_summary(self, user_id: str) -> Dict[str, Any]:
        """获取对话总结"""
        return self.dialogue_manager.get_conversation_summary(user_id)

    def close(self):
        """关闭连接"""
        self.kg_connector.close()