# knowledge_graph.py
from typing import Dict, List, Any
import logging
class KnowledgeGraphConnector:
    """知识图谱连接器（兼容归一化后参数）"""
    def __init__(self, uri: str = "bolt://127.0.0.1:7687",
                 username: str = "neo4j", password: str = "password"):
        self.uri = uri
        self.username = username
        self.password = password
        self.driver = None
        self.logger = logging.getLogger(__name__)

    def connect(self):
        try:
            from neo4j import GraphDatabase
            self.driver = GraphDatabase.driver(self.uri, auth=(self.username, self.password))
            with self.driver.session() as session:
                session.run("RETURN 1")
            self.logger.info("成功连接到知识图谱数据库")
            return True
        except Exception as e:
            self.logger.error(f"连接知识图谱失败: {e}")
            self.driver = None
            return False

    def execute_query(self, cypher_query: str, parameters: Dict = None) -> List[Dict[str, Any]]:
        if self.driver is None:
            return self._get_mock_data(cypher_query, parameters)
        try:
            with self.driver.session() as session:
                result = session.run(cypher_query, parameters or {})
                records = []
                for record in result:
                    record_dict = {}
                    for key in record.keys():
                        record_dict[key] = self._convert_neo4j_types(record[key])
                    records.append(record_dict)
                return records
        except Exception as e:
            self.logger.error(f"查询执行失败: {e}")
            return self._get_mock_data(cypher_query, parameters)

    def _convert_neo4j_types(self, value):
        if hasattr(value, '__class__'):
            class_name = value.__class__.__name__
            if class_name == 'Node':
                return dict(value)
            elif class_name == 'Relationship':
                return {
                    'type': value.type,
                    'start_node': dict(value.start_node),
                    'end_node': dict(value.end_node),
                    'properties': dict(value)
                }
            elif class_name == 'Path':
                return [self._convert_neo4j_types(node) for node in value.nodes]
        return value

    def _get_mock_data(self, cypher_query: str, parameters: Dict) -> List[Dict[str, Any]]:
        self.logger.info("使用模拟数据")
        # 兼容归一化后的参数（如param_name为纯数字）
        if "Alarm" in cypher_query and parameters.get('alarm_code'):
            alarm_code = parameters['alarm_code']
            return self._get_mock_alarm_data(alarm_code)
        elif "Symptom" in cypher_query and parameters.get('symptom'):
            symptom = parameters['symptom']
            return self._get_mock_symptom_data(symptom)
        elif "Parameter" in cypher_query and parameters.get('param_name'):
            param_name = parameters['param_name']
            # 提取纯数字（兼容带"参数"前缀的情况）
            param_key = re.findall(r'\d+', param_name)[0] if re.findall(r'\d+', param_name) else param_name
            return self._get_mock_parameter_data(param_key)
        else:
            return []

    def _get_mock_alarm_data(self, alarm_code: str) -> List[Dict[str, Any]]:
        alarm_data = {
            '401': [{
                'alarm': {'code': '401', 'description': '伺服驱动器未准备好', 'severity': '高'},
                'cause': {'description': '电源模块故障或驱动器内部报警'},
                'solution': {'steps': ['检查电源模块LED状态', '确认VRDY信号正常'], 'effectiveness': 0.9},
                'system': {'name': 'FANUC'},
                'component': [{'name': '伺服驱动器'}, {'name': '电源模块'}]
            }],
            '411': [{
                'alarm': {'code': '411', 'description': '伺服电机过载', 'severity': '中'},
                'cause': {'description': '机械负载过大或电机故障'},
                'solution': {'steps': ['检查机械传动系统', '测量电机电流'], 'effectiveness': 0.8},
                'system': {'name': 'FANUC'},
                'component': [{'name': '伺服电机'}, {'name': '机械传动'}]
            }]
        }
        return alarm_data.get(alarm_code, [])

    def _get_mock_symptom_data(self, symptom: str) -> List[Dict[str, Any]]:
        symptom_data = {
            '伺服电机振动': [{
                'symptom': {'name': '伺服电机振动', 'description': '电机运行时异常振动，伴随异响'},
                'alarm': [{'code': '410'}, {'code': '411'}],
                'solution': {'steps': ['检查机械传动间隙', '确认伺服参数设置'], 'effectiveness': 0.85},
                'component': [{'name': '伺服电机'}, {'name': '编码器'}]
            }],
            '振动': [{
                'symptom': {'name': '振动', 'description': '机械振动或电气干扰'},
                'alarm': [{'code': '410'}, {'code': '411'}],
                'solution': {'steps': ['检查机械传动系统间隙', '确认伺服参数设置'], 'effectiveness': 0.85},
                'component': [{'name': '伺服电机'}, {'name': '编码器'}]
            }],
            '不转': [{
                'symptom': {'name': '不转', 'description': '电机无法启动'},
                'alarm': [{'code': '401'}, {'code': '414'}],
                'solution': {'steps': ['检查电源供应', '确认使能信号'], 'effectiveness': 0.9},
                'component': [{'name': '电源模块'}, {'name': '驱动器'}]
            }]
        }
        return symptom_data.get(symptom, [])

    def _get_mock_parameter_data(self, param_name: str) -> List[Dict[str, Any]]:
        param_data = {
            '1320': [{
                'parameter': {'name': '1320', 'description': '伺服位置环增益'},
                'recommended_value': {'value': '1000-2000', 'unit': '1/s'},
                'system': {'name': 'FANUC'},
                'component': [{'name': '伺服系统'}]
            }],
            '1825': [{
                'parameter': {'name': '1825', 'description': '参考点偏移量'},
                'recommended_value': {'value': '5000-10000', 'unit': 'pulse'},
                'system': {'name': 'FANUC'},
                'component': [{'name': '回零系统'}]
            }]
        }
        return param_data.get(param_name, [])

    def close(self):
        if self.driver:
            self.driver.close()