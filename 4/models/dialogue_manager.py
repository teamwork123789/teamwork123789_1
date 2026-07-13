# dialogue_manager.py
from collections import deque
from datetime import datetime
from typing import Dict, List, Any


class DialogueState:
    """对话状态类 - 中期状态（待完善）
    
    中期检查说明：
    【已完成】基础状态管理框架
    【待实现】对话历史持久化
    【待实现】上下文理解与话题追踪
    """
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.conversation_history = deque(maxlen=10)
        self.mentioned_entities = deque(maxlen=15)
        self.current_topic = None
        self.start_time = datetime.now()
        self.turn_count = 0

    def add_interaction(self, user_input: str, system_response: Dict):
        """添加对话交互"""
        interaction = {
            'timestamp': datetime.now(),
            'user_input': user_input,
            'system_response': system_response,
            'turn_id': self.turn_count
        }
        self.conversation_history.append(interaction)
        self.turn_count += 1
        entities = system_response.get('entities', [])
        self.mentioned_entities.extend(entities)
        self.current_topic = system_response.get('intent', {}).get('primary_intent')


class DialogueManager:
    """对话管理器 - 中期状态（待完善）
    
    中期检查说明：
    【已完成】基础对话状态管理
    【待实现】多轮对话上下文理解
    【待实现】对话连续性分析
    【待实现】澄清问题生成
    【待实现】对话总结与摘要生成
    """
    def __init__(self):
        self.user_states = {}

    def get_user_state(self, user_id: str) -> DialogueState:
        """获取用户对话状态"""
        if user_id not in self.user_states:
            self.user_states[user_id] = DialogueState(user_id)
        return self.user_states[user_id]

    def update_dialogue(self, user_id: str, user_input: str,
                        system_response: Dict, intent: Dict) -> Dict[str, Any]:
        """更新对话状态（中期状态）"""
        state = self.get_user_state(user_id)
        state.add_interaction(user_input, system_response)

        return {
            'turn_count': state.turn_count,
            'current_topic': state.current_topic,
            'recent_entities': list(state.mentioned_entities)[-5:],
            'continuity_analysis': {
                'status': 'in_progress',
                'message': '对话连续性分析功能正在开发中'
            },
            'management_suggestions': [
                '【待实现】低置信度回答时建议用户补充信息',
                '【待实现】话题转换检测与确认',
                '【待实现】多轮对话上下文维护'
            ],
            'clarification_needed': {
                'status': 'in_progress',
                'message': '澄清问题生成功能正在开发中'
            },
            'session_duration': datetime.now() - state.start_time,
            'midterm_status': '对话管理器基础框架已完成，高级功能待实现'
        }

    def analyze_continuity(self, state: DialogueState) -> Dict[str, Any]:
        """分析对话连续性"""
        if len(state.conversation_history) < 2:
            return {'score': 0.0, 'type': 'new_session'}

        current = state.conversation_history[-1]
        previous = state.conversation_history[-2]

        current_entities = set(e['text'] for e in current['system_response'].get('entities', []))
        previous_entities = set(e['text'] for e in previous['system_response'].get('entities', []))

        entity_overlap = len(current_entities & previous_entities)
        total_entities = len(current_entities | previous_entities)

        continuity_score = entity_overlap / total_entities if total_entities > 0 else 0.0
        continuity_type = 'continuous' if continuity_score > 0.3 else 'topic_shift'

        return {
            'score': continuity_score,
            'type': continuity_type,
            'shared_entities': list(current_entities & previous_entities)
        }

    def generate_suggestions(self, state: DialogueState, response: Dict,
                             continuity: Dict) -> List[str]:
        """生成对话管理建议"""
        suggestions = []
        if response.get('confidence', 1.0) < 0.5:
            suggestions.append("当前回答置信度较低，建议请求用户提供更多信息")
        if continuity['score'] < 0.2 and state.turn_count > 1:
            suggestions.append("检测到话题转换，建议确认用户是否在讨论新问题")
        return suggestions

    def check_clarification_needed(self, response: Dict, continuity: Dict) -> Dict[str, Any]:
        """检查是否需要澄清"""
        clarification = {
            'needed': False,
            'type': None,
            'questions': []
        }
        if response.get('confidence', 1.0) < 0.4:
            clarification.update({
                'needed': True,
                'type': 'low_confidence',
                'questions': [
                    "您能提供更详细的故障现象吗？",
                    "请告诉我具体的系统型号"
                ]
            })
        return clarification

    def get_conversation_summary(self, user_id: str) -> Dict[str, Any]:
        """获取对话总结"""
        if user_id not in self.user_states:
            return {}

        state = self.user_states[user_id]
        topics = [turn['system_response'].get('intent', {}).get('primary_intent', 'unknown')
                  for turn in state.conversation_history]

        return {
            'user_id': user_id,
            'total_turns': state.turn_count,
            'main_topics': list(set(topics)),
            'discussed_entities': list(set(e['text'] for e in state.mentioned_entities)),
            'session_start': state.start_time,
            'session_duration': datetime.now() - state.start_time
        }
