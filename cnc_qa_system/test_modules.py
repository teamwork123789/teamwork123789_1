# test_modules.py - 测试张三负责的NLP模块
from models.question_classifier import QuestionClassifier
from models.entity_recognizer import CNCEntityRecognizer
from models.relation_extractor import RelationExtractor, IntentAnalyzer
from models.query_builder import CypherQueryBuilder

def test_question_classifier():
    """测试问题分类器"""
    print("=" * 50)
    print("测试问题分类器")
    print("=" * 50)
    
    classifier = QuestionClassifier()
    
    test_questions = [
        "报警417怎么处理",
        "伺服电机振动是什么原因",
        "参数1320怎么设置",
        "有没有类似的维修案例",
        "机床不转了怎么办"
    ]
    
    for q in test_questions:
        result = classifier.classify(q)
        print(f"问题: {q}")
        print(f"分类: {result['category']}, 置信度: {result['confidence']:.2f}")
        print("-" * 30)

def test_entity_recognizer():
    """测试实体识别器"""
    print("\n" + "=" * 50)
    print("测试实体识别器")
    print("=" * 50)
    
    recognizer = CNCEntityRecognizer()
    
    test_texts = [
        "报警417怎么处理",
        "FANUC系统报警ALM100",
        "伺服电机振动怎么解决",
        "参数1320是什么意思",
        "三菱M70系统主轴不转"
    ]
    
    for text in test_texts:
        entities = recognizer.extract_entities(text)
        print(f"文本: {text}")
        print(f"实体: {[e['text'] + '(' + e['type'] + ')' for e in entities]}")
        print("-" * 30)

def test_relation_extractor():
    """测试关系提取器"""
    print("\n" + "=" * 50)
    print("测试关系提取器")
    print("=" * 50)
    
    recognizer = CNCEntityRecognizer()
    extractor = RelationExtractor()
    analyzer = IntentAnalyzer()
    
    test_questions = [
        "报警417导致伺服电机振动",
        "FANUC系统的报警怎么处理"
    ]
    
    for q in test_questions:
        entities = recognizer.extract_entities(q)
        relations = extractor.extract_relations(q, entities)
        intent = analyzer.analyze_intent(q, entities, relations)
        
        print(f"问题: {q}")
        print(f"意图: {intent['primary_intent']}, 置信度: {intent['confidence']:.2f}")
        print(f"关系: {[r['type'] for r in relations]}")
        print("-" * 30)

def test_query_builder():
    """测试查询构建器"""
    print("\n" + "=" * 50)
    print("测试查询构建器")
    print("=" * 50)
    
    recognizer = CNCEntityRecognizer()
    analyzer = IntentAnalyzer()
    extractor = RelationExtractor()
    builder = CypherQueryBuilder()
    
    test_questions = [
        "报警417怎么处理",
        "伺服电机振动怎么办",
        "参数1320是什么意思"
    ]
    
    for q in test_questions:
        entities = recognizer.extract_entities(q)
        relations = extractor.extract_relations(q, entities)
        intent = analyzer.analyze_intent(q, entities, relations)
        query = builder.build_query(intent, entities)
        
        print(f"问题: {q}")
        print(f"意图: {intent['primary_intent']}")
        print(f"Cypher查询: {query.get('cypher_query', 'None')[:100]}...")
        print("-" * 30)

if __name__ == "__main__":
    test_question_classifier()
    test_entity_recognizer()
    test_relation_extractor()
    test_query_builder()
    print("\n所有测试完成!")
