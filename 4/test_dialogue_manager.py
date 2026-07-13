# test_dialogue_manager.py
import unittest
import sys
import os
import time

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from models.dialogue_manager import DialogueManager, DialogueState


class TestDialogueState(unittest.TestCase):
    """对话状态单元测试"""

    def setUp(self):
        self.state = DialogueState("test_user")

    def test_initialization(self):
        """测试初始化"""
        self.assertEqual(self.state.user_id, "test_user")
        self.assertEqual(self.state.turn_count, 0)
        self.assertIsNone(self.state.current_topic)

    def test_add_interaction(self):
        """测试添加交互"""
        response = {'entities': [{'text': 'ALM417'}], 'intent': {'primary_intent': 'alarm_code'}}
        self.state.add_interaction("报警417", response)
        
        self.assertEqual(self.state.turn_count, 1)
        self.assertEqual(len(self.state.conversation_history), 1)

    def test_conversation_history_limit(self):
        """测试对话历史限制"""
        for i in range(15):
            self.state.add_interaction(
                f"问题{i}",
                {'entities': [], 'intent': {'primary_intent': 'test'}}
            )
        
        self.assertLessEqual(len(self.state.conversation_history), 10)

    def test_mentioned_entities_tracking(self):
        """测试提及实体追踪"""
        response = {
            'entities': [{'text': 'ALM417'}, {'text': '振动'}],
            'intent': {'primary_intent': 'test'}
        }
        self.state.add_interaction("报警417", response)
        
        self.assertGreater(len(self.state.mentioned_entities), 0)


class TestDialogueManager(unittest.TestCase):
    """对话管理器单元测试"""

    def setUp(self):
        self.manager = DialogueManager()

    def test_get_user_state_new_user(self):
        """测试新用户获取状态"""
        state = self.manager.get_user_state("new_user")
        self.assertIsInstance(state, DialogueState)
        self.assertEqual(state.user_id, "new_user")

    def test_get_user_state_existing_user(self):
        """测试已有用户获取状态"""
        state1 = self.manager.get_user_state("existing_user")
        state2 = self.manager.get_user_state("existing_user")
        self.assertEqual(state1, state2)

    def test_update_dialogue(self):
        """测试更新对话"""
        response = self.manager.update_dialogue(
            user_id="test",
            user_input="报警417",
            system_response={'entities': [], 'intent': {'primary_intent': 'alarm_code'}},
            intent={'primary_intent': 'alarm_code'}
        )
        
        self.assertIn('turn_count', response)
        self.assertIn('current_topic', response)
        self.assertIn('midterm_status', response)

    def test_update_dialogue_increments_turn(self):
        """测试对话轮次递增"""
        self.manager.update_dialogue(
            "user1", "问题1",
            {'entities': [], 'intent': {}},
            {'primary_intent': 'test'}
        )
        self.manager.update_dialogue(
            "user1", "问题2",
            {'entities': [], 'intent': {}},
            {'primary_intent': 'test'}
        )
        
        state = self.manager.get_user_state("user1")
        self.assertEqual(state.turn_count, 2)

    def test_analyze_continuity_new_session(self):
        """测试新会话连续性分析"""
        state = DialogueState("test")
        result = self.manager.analyze_continuity(state)
        
        self.assertEqual(result['score'], 0.0)
        self.assertEqual(result['type'], 'new_session')

    def test_analyze_continuity_with_history(self):
        """测试有历史的连续性分析"""
        state = DialogueState("test")
        state.add_interaction("问题1", {'entities': [{'text': 'A'}], 'intent': {}})
        state.add_interaction("问题2", {'entities': [{'text': 'A'}], 'intent': {}})
        
        result = self.manager.analyze_continuity(state)
        
        self.assertGreater(result['score'], 0.0)

    def test_generate_suggestions_low_confidence(self):
        """测试低置信度建议生成"""
        state = DialogueState("test")
        response = {'confidence': 0.3}
        continuity = {'score': 0.5}
        
        suggestions = self.manager.generate_suggestions(state, response, continuity)
        
        self.assertGreater(len(suggestions), 0)

    def test_check_clarification_needed_low_confidence(self):
        """测试低置信度澄清需求"""
        response = {'confidence': 0.3}
        continuity = {'score': 0.5}
        
        result = self.manager.check_clarification_needed(response, continuity)
        
        self.assertTrue(result['needed'])
        self.assertEqual(result['type'], 'low_confidence')

    def test_check_clarification_not_needed_high_confidence(self):
        """测试高置信度不需澄清"""
        response = {'confidence': 0.8}
        continuity = {'score': 0.5}
        
        result = self.manager.check_clarification_needed(response, continuity)
        
        self.assertFalse(result['needed'])

    def test_get_conversation_summary_empty(self):
        """测试空对话总结"""
        result = self.manager.get_conversation_summary("nonexistent_user")
        self.assertEqual(result, {})

    def test_get_conversation_summary_with_history(self):
        """测试有历史的对话总结"""
        self.manager.update_dialogue(
            "summary_user", "问题1",
            {'entities': [{'text': '报警'}], 'intent': {'primary_intent': 'alarm'}},
            {'primary_intent': 'alarm'}
        )
        
        result = self.manager.get_conversation_summary("summary_user")
        
        self.assertIn('user_id', result)
        self.assertIn('total_turns', result)
        self.assertEqual(result['total_turns'], 1)


if __name__ == '__main__':
    unittest.main()
