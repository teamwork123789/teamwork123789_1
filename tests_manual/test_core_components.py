#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试核心组件

功能说明:
    测试各个核心组件的功能是否正常工作
    包括: 问题分类器、实体识别器、关系提取器、意图分析器、答案生成器
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_question_classifier():
    """测试问题分类器"""
    print("=" * 60)
    print("测试: QuestionClassifier - 问题分类器")
    print("=" * 60)
    
    from models.question_classifier import QuestionClassifier
    
    classifier = QuestionClassifier()
    
    test_cases = [
        ("ALM401报警怎么处理？", "alarm_code_query"),
        ("主轴不转的原因？", "fault_analysis"),
        ("参数1320应该设置多少？", "parameter_query"),
        ("伺服电机振动怎么办？", "fault_analysis"),
        ("FANUC系统显示ALM100", "alarm_code_query"),
        ("机械臂故障如何排查？", "fault_analysis"),
        ("参数2000是什么意思？", "parameter_query")
    ]
    
    all_pass = True
    for question, expected_category in test_cases:
        try:
            result = classifier.classify(question)
            actual_category = result.get('category', 'unknown')
            confidence = result.get('confidence', 0)
            
            status = "✅" if actual_category == expected_category else "❌"
            print(f"  {status} '{question}'")
            print(f"     期望: {expected_category}, 实际: {actual_category}, 置信度: {confidence:.2f}")
            
            if actual_category != expected_category:
                all_pass = False
                
        except Exception as e:
            print(f"  ❌ '{question}': {e}")
            all_pass = False
    
    if all_pass:
        print("\n🎉 问题分类器测试通过！")
    else:
        print("\n⚠️ 问题分类器测试部分失败")
    
    return all_pass


def test_entity_recognizer():
    """测试实体识别器"""
    print("\n" + "=" * 60)
    print("测试: CNCEntityRecognizer - 实体识别器")
    print("=" * 60)
    
    from models.entity_recognizer import CNCEntityRecognizer
    
    recognizer = CNCEntityRecognizer()
    
    test_cases = [
        ("ALM401报警怎么处理？", ["ALM401"]),
        ("FANUC系统显示ALM417怎么办？", ["ALM417"]),
        ("参数1320应该设置多少？", ["参数1320"]),
        ("伺服电机振动怎么办？", ["伺服电机振动"]),
        ("主轴不转的原因？", ["不转"])
    ]
    
    all_pass = True
    for question, expected_entities in test_cases:
        try:
            entities = recognizer.extract_entities(question)
            entity_texts = [e.get('text', '') for e in entities]
            entity_types = [e.get('type', '') for e in entities]
            
            found_expected = all(e in entity_texts for e in expected_entities)
            
            status = "✅" if found_expected else "❌"
            print(f"  {status} '{question}'")
            print(f"     期望实体: {expected_entities}")
            print(f"     识别结果: {list(zip(entity_texts, entity_types))}")
            
            if not found_expected:
                all_pass = False
                
        except Exception as e:
            print(f"  ❌ '{question}': {e}")
            all_pass = False
    
    if all_pass:
        print("\n🎉 实体识别器测试通过！")
    else:
        print("\n⚠️ 实体识别器测试部分失败")
    
    return all_pass


def test_relation_extractor():
    """测试关系提取器"""
    print("\n" + "=" * 60)
    print("测试: RelationExtractor - 关系提取器")
    print("=" * 60)
    
    from models.relation_extractor import RelationExtractor, IntentAnalyzer
    
    extractor = RelationExtractor()
    intent_analyzer = IntentAnalyzer()
    
    test_cases = [
        "ALM401报警怎么处理？",
        "主轴不转的原因？",
        "参数1320应该设置多少？"
    ]
    
    all_pass = True
    for question in test_cases:
        try:
            entities = []
            relations = extractor.extract_relations(question, entities)
            intent = intent_analyzer.analyze_intent(question, entities, relations)
            
            print(f"  ✅ '{question}'")
            print(f"     关系: {relations}")
            print(f"     主意图: {intent.get('primary_intent', 'unknown')}")
            print(f"     子意图: {intent.get('sub_intent', 'unknown')}")
            
            if not intent.get('primary_intent'):
                all_pass = False
                
        except Exception as e:
            print(f"  ❌ '{question}': {e}")
            all_pass = False
    
    if all_pass:
        print("\n🎉 关系提取器测试通过！")
    else:
        print("\n⚠️ 关系提取器测试部分失败")
    
    return all_pass


def test_query_builder():
    """测试查询构建器"""
    print("\n" + "=" * 60)
    print("测试: CypherQueryBuilder - 查询构建器")
    print("=" * 60)
    
    from models.query_builder import CypherQueryBuilder
    
    builder = CypherQueryBuilder()
    
    test_cases = [
        {
            'intent': {'primary_intent': 'alarm_code_query', 'sub_intent': 'solution'},
            'entities': [{'text': 'ALM401', 'type': 'ALARM_CODE', 'normalized': 'ALM401'}]
        },
        {
            'intent': {'primary_intent': 'fault_analysis', 'sub_intent': 'cause'},
            'entities': [{'text': '不转', 'type': 'SYMPTOM', 'normalized': '不转'}]
        },
        {
            'intent': {'primary_intent': 'parameter_query', 'sub_intent': 'value'},
            'entities': [{'text': '参数1320', 'type': 'PARAMETER', 'normalized': '1320'}]
        }
    ]
    
    all_pass = True
    for test_case in test_cases:
        try:
            query = builder.build_query(test_case['intent'], test_case['entities'])
            
            print(f"  ✅ 意图: {test_case['intent']['primary_intent']}")
            print(f"     查询类型: {query.get('query_type', 'unknown')}")
            print(f"     是否有Cypher: {'是' if query.get('cypher_query') else '否'}")
            
            if query.get('cypher_query'):
                print(f"     Cypher预览: {query['cypher_query'][:80]}...")
            
            if not query.get('query_type'):
                all_pass = False
                
        except Exception as e:
            print(f"  ❌ 构建查询失败: {e}")
            all_pass = False
    
    if all_pass:
        print("\n🎉 查询构建器测试通过！")
    else:
        print("\n⚠️ 查询构建器测试部分失败")
    
    return all_pass


def test_answer_generator():
    """测试答案生成器"""
    print("\n" + "=" * 60)
    print("测试: AnswerGenerator - 答案生成器")
    print("=" * 60)
    
    from models.answer_generator import AnswerGenerator
    
    generator = AnswerGenerator()
    
    test_cases = [
        {
            'query': {'query_type': 'alarm_solution'},
            'question': 'ALM401报警怎么处理？',
            'intent': {'primary_intent': 'alarm_query', 'sub_intent': 'solution'}
        },
        {
            'query': {'query_type': 'symptom_cause'},
            'question': '主轴不转的原因？',
            'intent': {'primary_intent': 'symptom_query', 'sub_intent': 'cause'}
        }
    ]
    
    all_pass = True
    for test_case in test_cases:
        try:
            answer = generator.generate_answer(
                test_case['query'],
                test_case['question'],
                test_case['intent']
            )
            
            print(f"  ✅ 问题: {test_case['question']}")
            print(f"     答案类型: {answer.get('answer_type', 'unknown')}")
            print(f"     自然语言答案预览: {answer.get('natural_answer', '')[:100]}...")
            print(f"     置信度: {answer.get('confidence', 0)}")
            
            if not answer.get('natural_answer'):
                all_pass = False
                
        except Exception as e:
            print(f"  ❌ 生成答案失败: {e}")
            all_pass = False
    
    if all_pass:
        print("\n🎉 答案生成器测试通过！")
    else:
        print("\n⚠️ 答案生成器测试部分失败")
    
    return all_pass


def test_dialogue_manager():
    """测试对话管理器"""
    print("\n" + "=" * 60)
    print("测试: DialogueManager - 对话管理器")
    print("=" * 60)
    
    from models.dialogue_manager import DialogueManager
    
    manager = DialogueManager()
    
    user_id = "test_user"
    
    # 添加对话
    try:
        answer = {'natural_answer': '测试答案', 'confidence': 0.8}
        intent = {'primary_intent': 'alarm_query'}
        
        context = manager.update_dialogue(user_id, "ALM401报警怎么处理？", answer, intent)
        print(f"  ✅ 添加对话成功")
        print(f"     对话ID: {context.get('dialogue_id', 'unknown')}")
        print(f"     历史记录数: {len(context.get('history', []))}")
        
        # 获取对话总结
        summary = manager.get_conversation_summary(user_id)
        print(f"  ✅ 获取对话总结成功")
        print(f"     总问题数: {summary.get('total_questions', 0)}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ 对话管理器测试失败: {e}")
        return False


def test_knowledge_graph_connector():
    """测试知识图谱连接器"""
    print("\n" + "=" * 60)
    print("测试: KnowledgeGraphConnector - 知识图谱连接器")
    print("=" * 60)
    
    from models.knowledge_graph import KnowledgeGraphConnector
    
    connector = KnowledgeGraphConnector(
        uri="bolt://127.0.0.1:7687",
        username="neo4j",
        password="password"
    )
    
    print(f"  连接器状态: {'已连接' if connector.driver else '未连接'}")
    
    if connector.driver:
        try:
            stats = connector.get_database_stats()
            print(f"  ✅ 数据库统计: {stats}")
            connector.close()
            return True
        except Exception as e:
            print(f"  ❌ 查询失败: {e}")
            connector.close()
            return False
    else:
        print("  ⚠️ Neo4j未连接，跳过数据库查询测试")
        return True


if __name__ == "__main__":
    print("\n" + "#" * 60)
    print("# CNC数控机床故障诊断系统 - 核心组件测试")
    print("#" * 60)
    print("\n测试环境:")
    print(f"  Python版本: {sys.version}")
    print(f"  注意: 需要Neo4j数据库连接才能测试知识图谱查询")
    print("\n" + "-" * 60)
    
    results = []
    results.append(test_question_classifier())
    results.append(test_entity_recognizer())
    results.append(test_relation_extractor())
    results.append(test_query_builder())
    results.append(test_answer_generator())
    results.append(test_dialogue_manager())
    results.append(test_knowledge_graph_connector())
    
    print("\n" + "#" * 60)
    if all(results):
        print("# 所有核心组件测试通过！")
    else:
        print("# 部分测试失败")
    print("#" * 60)