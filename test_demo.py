# test_demo.py - 用于快速测试
from core_engine import CNCQAEngine


def quick_test():
    engine = CNCQAEngine(
        kg_uri="bolt://127.0.0.1:7687",  # Neo4j本地默认连接地址（字符串类型，非字节）
        kg_username="neo4j",  # Neo4j默认用户名
        kg_password="password",  # 替换为你的Neo4j密码（若未安装，先填默认值）
        # use_simulation=True  # 可选：启用模拟模式，无需实际Neo4j也能运行
    )

    while True:
        question = input("\n请输入问题 (输入 'quit' 退出): ")
        if question.lower() == 'quit':
            break

        response = engine.process_question(question, "neo4j")
        print(f"\n答案: {response['answer']['natural_answer']}")
        print(f"置信度: {response['answer']['confidence']:.2f}")


if __name__ == "__main__":
    quick_test()