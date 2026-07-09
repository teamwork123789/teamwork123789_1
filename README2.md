# CNC数控机床故障诊断系统

这是一个基于知识图谱的CNC数控机床故障诊断问答系统，提供了Web界面供用户进行交互。

## 项目结构

```
.
├── controllers/              # Web控制器和路由处理
│   ├── __init__.py
│   └── qianduanyemian.py     # Flask Web应用主文件
├── models/                   # 核心引擎和数据模型
│   ├── __init__.py
│   ├── core_engine.py        # 核心问答引擎
│   ├── question_classifier.py # 问题分类器
│   ├── entity_recognizer.py  # 实体识别器
│   ├── relation_extractor.py  # 关系提取器
│   ├── query_builder.py      # 查询构建器
│   ├── answer_generator.py   # 答案生成器
│   ├── knowledge_graph.py    # 知识图谱连接器
│   └── dialogue_manager.py   # 对话管理器
├── data_processing/          # 数据处理和导入工具
│   ├── __init__.py
│   ├── addData.py            # 控制台数据导入工具
│   ├── oringindata.py        # 原始数据导入
│   ├── clean_kg.py           # 知识图谱数据清理
│   ├── verify_kg.py          # 知识图谱验证
│   └── detailed_verify.py    # 详细验证
├── utils/                    # 测试和实用工具
│   ├── __init__.py
│   ├── houduantest.py        # 后端测试
│   ├── test_demo.py          # 快速测试
│   └── test_kg_version.py    # 知识图谱版本测试
├── static/                   # 静态资源文件
│   ├── style.css
│   └── script.js
├── templates/                # HTML模板文件
│   └── index.html
├── run_app.py                # 启动Web应用
├── run_tests.py              # 运行测试
├── README.md                 # 项目说明文档
└── requirements.txt          # 依赖包列表
```

## 功能特点

- 报警代码查询（如 ALM401）
- 故障现象分析（如 伺服电机振动）
- 参数设置指导（如 参数1320）
- 实体识别和意图分析
- 置信度评估

## 安装和运行

1. 确保已安装所有依赖包：
   ```
   pip install -r requirements.txt
   ```

2. 确保Neo4j数据库正在运行，并已导入相关数据

3. 运行Web应用：
   ```
   python run_app.py
   ```

4. 在浏览器中访问 `http://localhost:5000`

## 测试工具

运行测试脚本：
```
python run_tests.py
```

可以选择运行不同类型的测试:
- 快速测试: 交互式问答测试
- 后端测试: 预设问题测试
- 知识图谱版本测试: 知识图谱功能测试

## 使用说明

在输入框中输入与CNC数控机床相关的故障问题，例如：
- "FANUC系统显示ALM401报警怎么处理？"
- "伺服电机振动是什么原因？"
- "参数1320应该设置多少？"

系统会分析问题并给出相应的解决方案。

## 注意事项

- 由于文件已重新组织，导入路径已更新
- 如果遇到导入错误，请检查Python路径设置
- 确保Neo4j数据库服务正在运行