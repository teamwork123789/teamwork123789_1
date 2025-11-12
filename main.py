# main.py
from core_engine import CNCQAEngine
def main():
    # 初始化问答引擎：请替换kg_password为你的Neo4j密码！
    qa_engine = CNCQAEngine(
        kg_uri="bolt://127.0.0.1:7687",  # Neo4j本地默认地址
        kg_username="neo4j",              # Neo4j默认用户名
        kg_password="password" # 替换为你在Neo4j Desktop设置的密码！
    )
    print("=== 数控机床故障维修智能问答系统 ===\n")

    # 测试问题
    test_questions = [
        "FANUC系统显示ALM401报警怎么处理？",
        "伺服电机振动是什么原因？",
        "参数1320应该设置多少？"
    ]

    # 单个问题测试
    print("1. 单个问题测试:")

    question = "电源无法接通"
    # question = "FANUC系统ALM401报警"
    response = qa_engine.process_question(question, "user_001")
    print(f"问题: {response['question']}")
    print(f"分类: {response['classification']['category']}")
    print(f"意图: {response['intent']['primary_intent']}")
    print(f"答案: {response['answer']['natural_answer']}")
    print(f"置信度: {response['answer']['confidence']:.2f}")
    print("\n识别到的实体:")
    for entity in response['entities']:
        print(f"  - {entity['text']} ({entity['type']})")

    # 批量测试
    print("\n2. 批量测试:")
    for i, question in enumerate(test_questions, 1):
        print(f"\n{i}. 问题: {question}")
        response = qa_engine.process_question(question, f"test_user_{i}")
        print(f"   答案: {response['answer']['natural_answer']}")
if __name__ == "__main__":
    main()