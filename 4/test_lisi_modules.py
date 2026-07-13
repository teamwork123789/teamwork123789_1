# test_lisi_modules.py - 测试李四负责的模块
import sys
import os

# 添加当前目录到路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from models.knowledge_graph import KnowledgeGraphConnector
from models.answer_generator import AnswerGenerator
from models.dialogue_manager import DialogueManager, DialogueState


def test_knowledge_graph():
    print("=" * 50)
    print("测试知识图谱连接器")
    print("=" * 50)
    
    kg = KnowledgeGraphConnector(
        uri="bolt://127.0.0.1:7687",
        username="neo4j",
        password="password"
    )
    
    print(f"连接状态: {'已连接' if kg.driver else '未连接'}")
    
    if kg.driver:
        stats = kg.get_database_stats()
        print(f"数据库统计: {stats}")
        
        alarms = kg.get_alarm_data("ALM417")
        print(f"报警数据查询结果数: {len(alarms)}")
    else:
        print("注意: 未连接到Neo4j数据库，测试跳过数据库查询")
    
    kg.close()
    print("知识图谱连接器测试完成")


def test_answer_generator():
    print("\n" + "=" * 50)
    print("测试答案生成器")
    print("=" * 50)
    
    generator = AnswerGenerator()
    
    query_info = {
        'query_type': 'alarm_code_query',
        'parameters': {'alarm_code': '417'}
    }
    intent = {'primary_intent': 'alarm_code_query'}
    
    result = generator.generate_answer(query_info, "报警417怎么处理", intent)
    
    print(f"答案类型: {result['answer_type']}")
    print(f"置信度: {result['confidence']}")
    print(f"数据来源: {result['data_source']}")
    
    generator.close()
    print("答案生成器测试完成")


def test_dialogue_manager():
    print("\n" + "=" * 50)
    print("测试对话管理器")
    print("=" * 50)
    
    manager = DialogueManager()
    
    response = manager.update_dialogue(
        user_id="test_user",
        user_input="报警417怎么处理",
        system_response={'entities': [], 'intent': {'primary_intent': 'alarm_code_query'}},
        intent={'primary_intent': 'alarm_code_query'}
    )
    
    print(f"对话轮次: {response['turn_count']}")
    print(f"当前话题: {response['current_topic']}")
    print(f"中期状态: {response['midterm_status']}")
    
    state = manager.get_user_state("test_user")
    print(f"用户状态 - 对话历史数: {len(state.conversation_history)}")
    
    print("对话管理器测试完成")


if __name__ == "__main__":
    print("\n" + "#" * 60)
    print("# 李四负责模块测试")
    print("#" * 60 + "\n")
    
    test_knowledge_graph()
    test_answer_generator()
    test_dialogue_manager()
    
    print("\n所有测试完成!")
