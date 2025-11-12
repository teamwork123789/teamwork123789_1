# test_kg_version.py
from core_engine import CNCQAEngine


def test_kg_system():
    print("=== 知识图谱版本测试 ===\n")

    try:
        # 初始化知识图谱引擎 - 使用模拟模式
        engine = CNCQAEngine(
            kg_uri="bolt://localhost:7687",  # Neo4j地址
            kg_username="neo4j",  # 用户名
            kg_password="password",  # 密码
            use_simulation=True  # 启用模拟模式
        )
        print("✅ 引擎初始化成功（模拟模式）\n")

    except Exception as e:
        print(f"❌ 引擎初始化失败: {e}")
        # 尝试使用默认参数初始化（可能自动启用模拟模式）
        try:
            engine = CNCQAEngine()
            print("✅ 引擎初始化成功（默认模拟模式）\n")
        except Exception as e2:
            print(f"❌ 默认初始化也失败: {e2}")
            return

    test_questions = [
        "FANUC系统ALM401报警",
        "伺服电机振动怎么办",
        "参数1320设置多少",
        "SIEMENS系统PS101报警",
        "主轴不转故障"
    ]

    for i, question in enumerate(test_questions, 1):
        print(f"🔍 [{i}] 问题: {question}")
        try:
            response = engine.process_question(question, f"kg_user_{i}")

            if response['success']:
                print(f"✅ 数据源: {response.get('data_source', 'unknown')}")
                print(f"✅ 知识图谱结果数: {response.get('kg_result_count', 0)}")
                print(f"✅ 置信度: {response['answer']['confidence']:.2f}")
                print(f"📝 答案:\n{response['answer']['natural_answer']}")

                # 显示查询信息
                query_info = response['query']
                print(f"🔧 查询类型: {query_info['query_type']}")
                print(f"🔧 查询参数: {query_info['parameters']}")
            else:
                print(f"❌ 错误: {response['error']}")

        except Exception as e:
            print(f"❌ 处理问题时出错: {e}")

        print("=" * 80)

    # 关闭连接
    try:
        engine.close()
        print("✅ 引擎连接已关闭")
    except:
        pass


if __name__ == "__main__":
    test_kg_system()