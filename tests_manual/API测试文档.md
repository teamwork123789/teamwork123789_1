# CNC数控机床故障诊断系统 - API测试文档

## 测试环境

- **基础URL**: http://127.0.0.1:5000
- **服务器**: Flask 内置开发服务器
- **数据库**: Neo4j (bolt://127.0.0.1:7687)
- **认证**: 无需认证

---

## API端点列表

| 端点 | 方法 | 功能 | 是否需要数据库 |
|------|------|------|----------------|
| `/` | GET | 渲染主页面 | 否 |
| `/ask` | POST | 处理用户问题 | 是 |
| `/shutdown` | POST | 关闭服务器 | 否 |
| `/static/style.css` | GET | 获取样式文件 | 否 |
| `/static/script.js` | GET | 获取脚本文件 | 否 |

---

## 1. GET / - 主页面

### 请求

```
GET http://127.0.0.1:5000/
```

### 响应

- **状态码**: 200 OK
- **Content-Type**: text/html

### 响应内容包含

- 页面标题: "CNC数控机床故障诊断系统"
- 问题表单: `questionForm`
- 聊天历史: `chatHistory`
- 知识图谱容器: `knowledgeGraph`
- 快速提问按钮

### Postman测试步骤

1. 新建请求
2. 选择 GET 方法
3. 输入 URL: http://127.0.0.1:5000/
4. 点击 "Send"
5. 验证响应状态码为 200

---

## 2. POST /ask - 问题处理接口

### 请求

```
POST http://127.0.0.1:5000/ask
Content-Type: application/json
```

### 请求体

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| question | string | 是 | 用户问题文本 |

### 请求示例

```json
{
    "question": "ALM401报警怎么处理？"
}
```

### 响应

- **状态码**: 200 OK

### 响应体

| 字段 | 类型 | 说明 |
|------|------|------|
| question | string | 用户原始问题 |
| answer | string | 自然语言答案 |
| confidence | float | 答案置信度 (0-1) |
| entities | array | 识别出的实体列表 |
| intent | string | 问题意图 |

### 响应示例

```json
{
    "question": "ALM401报警怎么处理？",
    "answer": "ALM401报警表示X轴伺服报警。可能原因：1. 编码器电缆断线；2. 伺服放大器故障；3. 电机过载保护。解决方案：1. 检查编码器电缆连接；2. 更换伺服放大器；3. 降低负载。",
    "confidence": 0.92,
    "entities": [
        {"text": "ALM401", "type": "ALARM"}
    ],
    "intent": "alarm_query"
}
```

### 错误响应

- **400 Bad Request**: 问题为空

```json
{
    "error": "问题不能为空"
}
```

- **500 Internal Server Error**: 处理异常

```json
{
    "error": "处理问题时出错: xxx"
}
```

### Postman测试步骤

1. 新建请求
2. 选择 POST 方法
3. 输入 URL: http://127.0.0.1:5000/ask
4. 在 "Body" 标签中选择 "raw" 和 "JSON"
5. 输入请求体
6. 点击 "Send"
7. 验证响应状态码和内容

### 测试用例

#### 报警类问题

| 测试问题 | 预期意图 | 预期实体 |
|----------|----------|----------|
| ALM401报警怎么处理？ | alarm_query | ALM401 |
| FANUC系统显示ALM417怎么办？ | alarm_query | ALM417 |
| 报警ALM100是什么意思？ | alarm_query | ALM100 |

#### 故障现象类问题

| 测试问题 | 预期意图 | 预期实体 |
|----------|----------|----------|
| 主轴不转的原因？ | symptom_query | 主轴 |
| 伺服电机振动怎么办？ | symptom_query | 伺服电机 |
| 主轴温度过高如何解决？ | symptom_query | 主轴 |

#### 参数类问题

| 测试问题 | 预期意图 | 预期实体 |
|----------|----------|----------|
| 参数1320应该设置多少？ | parameter_query | 1320 |
| 参数1825 | parameter_query | 1825 |
| 伺服参数怎么调整？ | parameter_query | 参数 |

#### 边界测试

| 测试问题 | 预期结果 |
|----------|----------|
| (空字符串) | 400错误，提示"问题不能为空" |
| " " (空格) | 400错误，提示"问题不能为空" |

---

## 3. POST /shutdown - 服务器关闭接口

### 请求

```
POST http://127.0.0.1:5000/shutdown
```

### 响应

- **状态码**: 200 OK
- **响应内容**: "Server shutting down..."

### 注意

此接口会关闭Flask服务器，请谨慎使用。

---

## 4. GET /static/style.css - 样式文件

### 请求

```
GET http://127.0.0.1:5000/static/style.css
```

### 响应

- **状态码**: 200 OK
- **Content-Type**: text/css

---

## 5. GET /static/script.js - 脚本文件

### 请求

```
GET http://127.0.0.1:5000/static/script.js
```

### 响应

- **状态码**: 200 OK
- **Content-Type**: application/javascript

---

## 测试注意事项

### 数据库依赖

- 问答功能需要Neo4j数据库连接
- 如果Neo4j未启动，`/ask`接口仍会返回结果，但答案可能为空或基于规则的默认答案
- 数据库连接配置在 `controllers/qianduanyemian.py` 中：
  - URI: bolt://127.0.0.1:7687
  - Username: neo4j
  - Password: password

### 测试步骤建议

1. **启动Flask应用**:
   ```bash
   conda activate cnc_qa
   python -m controllers.qianduanyemian
   ```

2. **运行自动化测试**:
   ```bash
   cd tests_manual
   python test_api_index.py      # 测试主页面
   python test_api_ask.py        # 测试问答接口
   python test_core_components.py # 测试核心组件
   ```

3. **手动测试**:
   - 使用Postman按上述文档测试各个端点
   - 在浏览器中访问 http://127.0.0.1:5000 测试前端界面

### 预期行为（Neo4j未连接时）

- 主页面正常显示
- 静态资源正常加载
- `/ask`接口返回默认答案或错误提示
- 知识图谱区域为空

### 预期行为（Neo4j连接时）

- 所有问答功能正常工作
- 知识图谱显示相关实体关系
- 答案基于数据库中的实际数据

---

## 故障排查

### 常见问题

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| 无法访问 http://127.0.0.1:5000 | Flask未启动 | 运行 `python -m controllers.qianduanyemian` |
| 500错误 | 代码异常 | 查看控制台错误日志 |
| 答案为空 | Neo4j未连接或无数据 | 启动Neo4j并导入数据 |
| 静态资源404 | Flask配置问题 | 检查static_folder配置 |

### 日志查看

Flask应用启动后会在控制台输出日志：
- 访问日志
- 调试信息（问题意图、查询信息、答案内容）
- 错误信息