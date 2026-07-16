# 李四负责模块 - 知识图谱与答案生成模块

本目录包含李四负责的三个核心模块，用于CNC数控机床故障诊断系统。

## 模块说明

| 文件 | 类 | 功能描述 |
|------|-----|----------|
| knowledge_graph.py | KnowledgeGraphConnector | Neo4j知识图谱连接器 - 数据库连接和查询 |
| answer_generator.py | AnswerGenerator | 答案生成器 - 根据查询结果生成答案 |
| dialogue_manager.py | DialogueManager, DialogueState | 对话管理器 - 多轮对话状态管理 |

## 安装依赖

```bash
pip install -r requirements.txt
```

## 运行测试

```bash
python test_lisi_modules.py
```

## 模块功能详解

### 1. KnowledgeGraphConnector（知识图谱连接器）

- Neo4j数据库连接管理
- Cypher查询执行
- 报警/故障现象/参数数据查询
- 数据库统计信息获取

### 2. AnswerGenerator（答案生成器）

- 答案模板定义
- 知识图谱数据解析
- 自然语言答案生成
- 结构化答案输出
- 结果排序与相关性计算

### 3. DialogueManager（对话管理器）

- 用户对话状态管理
- 对话历史记录
- 连续性分析（待实现）
- 澄清问题生成（待实现）

## 中期状态说明

所有模块均已完成基础框架搭建，处于中期开发状态：
- 【已完成】基础框架和连接管理
- 【待实现】高级查询优化
- 【待实现】答案模板优化
- 【待实现】对话上下文理解
