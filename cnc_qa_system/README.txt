# 张三负责模块 - NLP处理模块

本目录包含张三负责的四个核心NLP模块，用于CNC数控机床故障诊断系统。

## 模块说明

| 文件 | 类 | 功能描述 |
|------|-----|----------|
| question_classifier.py | QuestionClassifier | 问题分类器 - 基于规则的问题类型识别 |
| entity_recognizer.py | CNCEntityRecognizer | 实体识别器 - 识别报警代码、组件、故障现象等实体 |
| relation_extractor.py | RelationExtractor, IntentAnalyzer | 关系提取器和意图分析器 |
| query_builder.py | CypherQueryBuilder | Cypher查询构建器 - 生成Neo4j图数据库查询 |

## 安装依赖

```bash
pip install -r requirements.txt
```

## 运行测试

```bash
python test_modules.py
```

## 中期状态说明

所有模块均已完成基础框架搭建，处于中期开发状态：
- 【已完成】基于规则的基础功能
- 【待实现】机器学习/深度学习模型集成
- 【待实现】性能优化与准确率提升
