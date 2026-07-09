# knowledge_graph.py
import logging
import re
from typing import Dict, List, Any

from neo4j import GraphDatabase, basic_auth
from neo4j.exceptions import ServiceUnavailable, AuthError, Neo4jError


class KnowledgeGraphConnector:
    """知识图谱连接器 - 中期状态（待完善）
    
    中期检查说明：
    【已完成】Neo4j数据库连接管理
    【已完成】基础Cypher查询执行
    【待实现】连接池优化
    【待实现】查询缓存机制
    【待实现】事务管理增强
    """
    def __init__(self, uri: str = "bolt://127.0.0.1:7687",
                 username: str = "neo4j", password: str = "password"):
        self.uri = uri
        self.username = username
        self.password = password
        self.driver = None
        self.logger = logging.getLogger(__name__)
        if uri and username and password:
            self.connect()

    def connect(self):
        """连接到Neo4j数据库"""
        if not self.uri or not self.username or not self.password:
            self.logger.warning("未提供数据库连接信息，跳过数据库连接")
            return False
            
        try:
            self.driver = GraphDatabase.driver(
                self.uri,
                auth=basic_auth(self.username, self.password),
                connection_timeout=5
            )
            with self.driver.session() as session:
                session.run("RETURN 1")
            self.logger.info("成功连接到知识图谱数据库")
            return True
        except AuthError as e:
            self.logger.error(f"Neo4j认证失败: {e}")
            self.driver = None
            return False
        except ServiceUnavailable as e:
            self.logger.error(f"Neo4j服务不可用: {e}")
            self.driver = None
            return False
        except Exception as e:
            self.logger.error(f"连接知识图谱失败: {e}")
            self.driver = None
            return False

    def execute_query(self, cypher_query: str, parameters: Dict = None) -> List[Dict[str, Any]]:
        """执行Cypher查询"""
        if self.driver is None:
            self.logger.error("数据库连接不可用，无法执行查询")
            return []

        try:
            return self._execute_real_query(cypher_query, parameters or {})
        except Exception as e:
            self.logger.error(f"数据库查询失败: {e}")
            return []

    def _execute_real_query(self, cypher_query: str, parameters: Dict) -> List[Dict[str, Any]]:
        """执行真实的数据库查询"""
        try:
            with self.driver.session() as session:
                result = session.run(cypher_query, parameters)
                records = []
                for record in result:
                    record_dict = {}
                    for key in record.keys():
                        value = record[key]
                        record_dict[key] = self._convert_neo4j_types(value)
                    records.append(record_dict)
                self.logger.info(f"成功执行查询，返回 {len(records)} 条记录")
                return records
        except Neo4jError as e:
            self.logger.error(f"Neo4j查询错误: {e}")
            raise
        except Exception as e:
            self.logger.error(f"查询执行失败: {e}")
            raise

    def _convert_neo4j_types(self, value):
        """转换Neo4j数据类型为Python原生类型"""
        if value is None:
            return None
        if hasattr(value, 'labels') and hasattr(value, 'items'):
            node_dict = dict(value)
            node_dict['_labels'] = list(value.labels)
            return node_dict
        if hasattr(value, 'type') and hasattr(value, 'items'):
            rel_dict = dict(value)
            rel_dict['_type'] = value.type
            if hasattr(value, 'start_node') and value.start_node:
                rel_dict['_start_node'] = self._convert_neo4j_types(value.start_node)
            if hasattr(value, 'end_node') and value.end_node:
                rel_dict['_end_node'] = self._convert_neo4j_types(value.end_node)
            return rel_dict
        if hasattr(value, 'nodes') and hasattr(value, 'relationships'):
            path_dict = {
                'nodes': [self._convert_neo4j_types(node) for node in value.nodes],
                'relationships': [self._convert_neo4j_types(rel) for rel in value.relationships]
            }
            return path_dict
        if isinstance(value, list):
            return [self._convert_neo4j_types(item) for item in value]
        return value

    def get_alarm_data(self, alarm_code: str) -> List[Dict[str, Any]]:
        """获取报警数据"""
        if not self.driver:
            return []
        if not alarm_code.startswith('ALM') and alarm_code.isdigit():
            alarm_code = f"ALM{alarm_code}"
        cypher_query = """
        MATCH (a:Alarm {code: $alarm_code})
        OPTIONAL MATCH (a)-[:HAS_CAUSE]->(c:Cause)
        OPTIONAL MATCH (a)-[:HAS_SOLUTION]->(s:Solution)
        OPTIONAL MATCH (cat:FailureCategory)-[:CONTAINS_ALARM]->(a)
        RETURN a, collect(DISTINCT c.desc) as causes,
               collect(DISTINCT s.steps) as solution_steps,
               cat.name as category
        """
        return self.execute_query(cypher_query, {'alarm_code': alarm_code})

    def get_symptom_data(self, symptom: str) -> List[Dict[str, Any]]:
        """获取故障现象数据"""
        if not self.driver:
            return []
        cypher_query = """
        MATCH (s:Symptom {name: $symptom})
        OPTIONAL MATCH (s)-[:RELATED_TO]->(a:Alarm)
        OPTIONAL MATCH (a)-[:HAS_SOLUTION]->(sol:Solution)
        RETURN s, collect(DISTINCT a) as related_alarms,
               collect(DISTINCT sol.steps) as solution_steps
        """
        return self.execute_query(cypher_query, {'symptom': symptom})

    def get_parameter_data(self, param_name: str) -> List[Dict[str, Any]]:
        """获取参数数据"""
        if not self.driver:
            return []
        param_key = re.findall(r'\d+', param_name)[0] if re.findall(r'\d+', param_name) else param_name
        cypher_query = """
        MATCH (p:Parameter {name: $param_name})
        OPTIONAL MATCH (p)-[:HAS_RECOMMENDATION]->(sol:Solution)
        OPTIONAL MATCH (p)-[:APPLICABLE_TO]->(sys:System)
        RETURN p, sol, collect(DISTINCT sys.name) as systems
        """
        return self.execute_query(cypher_query, {'param_name': param_key})

    def test_connection(self):
        """测试数据库连接"""
        if not self.driver:
            return False
        try:
            test_queries = [
                "MATCH (a:Alarm) RETURN count(a) as alarm_count",
                "MATCH (s:Symptom) RETURN count(s) as symptom_count",
                "MATCH (p:Parameter) RETURN count(p) as parameter_count"
            ]
            with self.driver.session() as session:
                for query in test_queries:
                    result = session.run(query)
                    record = result.single()
                    if record:
                        count = record[0]
                        self.logger.info(f"测试查询成功: {query} -> {count} 条记录")
            return True
        except Exception as e:
            self.logger.error(f"连接测试失败: {e}")
            return False

    def get_database_stats(self):
        """获取数据库统计信息"""
        if not self.driver:
            return {}
        try:
            stats_queries = {
                "alarms": "MATCH (a:Alarm) RETURN count(a) as count",
                "symptoms": "MATCH (s:Symptom) RETURN count(s) as count",
                "parameters": "MATCH (p:Parameter) RETURN count(p) as count",
                "solutions": "MATCH (sol:Solution) RETURN count(sol) as count",
                "systems": "MATCH (sys:System) RETURN count(sys) as count"
            }
            stats = {}
            with self.driver.session() as session:
                for key, query in stats_queries.items():
                    result = session.run(query)
                    record = result.single()
                    if record:
                        stats[key] = record[0]
            self.logger.info(f"数据库统计: {stats}")
            return stats
        except Exception as e:
            self.logger.error(f"获取数据库统计失败: {e}")
            return {}

    def close(self):
        """关闭数据库连接"""
        if self.driver:
            try:
                self.driver.close()
                self.logger.info("Neo4j连接已关闭")
            except Exception as e:
                self.logger.error(f"关闭Neo4j连接时出错: {e}")
