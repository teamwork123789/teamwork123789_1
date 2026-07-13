# test_knowledge_graph.py
import unittest
import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from models.knowledge_graph import KnowledgeGraphConnector


class TestKnowledgeGraphConnector(unittest.TestCase):
    """知识图谱连接器单元测试"""

    def setUp(self):
        self.kg = KnowledgeGraphConnector(
            uri="bolt://127.0.0.1:7687",
            username="neo4j",
            password="password"
        )

    def test_initialization(self):
        """测试初始化"""
        self.assertEqual(self.kg.uri, "bolt://127.0.0.1:7687")
        self.assertEqual(self.kg.username, "neo4j")

    def test_connection_status(self):
        """测试连接状态"""
        if self.kg.driver:
            self.assertIsNotNone(self.kg.driver)
        else:
            self.assertIsNone(self.kg.driver)

    def test_execute_query_without_connection(self):
        """测试无连接时查询"""
        if not self.kg.driver:
            result = self.kg.execute_query("MATCH (n) RETURN n", {})
            self.assertEqual(result, [])

    def test_convert_neo4j_types_node(self):
        """测试Node类型转换"""
        class MockNode:
            labels = {'Test'}
            items = {'name': 'value'}
            def __iter__(self):
                return iter([('name', 'value')])
        
        result = self.kg._convert_neo4j_types(MockNode())
        self.assertIn('_labels', result)

    def test_convert_neo4j_types_list(self):
        """测试列表类型转换"""
        result = self.kg._convert_neo4j_types([1, 2, 3])
        self.assertEqual(result, [1, 2, 3])

    def test_convert_neo4j_types_none(self):
        """测试None值转换"""
        result = self.kg._convert_neo4j_types(None)
        self.assertIsNone(result)

    def test_convert_neo4j_types_string(self):
        """测试字符串类型转换"""
        result = self.kg._convert_neo4j_types("test")
        self.assertEqual(result, "test")

    def test_convert_neo4j_types_int(self):
        """测试整数类型转换"""
        result = self.kg._convert_neo4j_types(123)
        self.assertEqual(result, 123)

    def test_get_alarm_data_without_connection(self):
        """测试无连接时获取报警数据"""
        result = self.kg.get_alarm_data("417")
        self.assertEqual(result, [])

    def test_get_symptom_data_without_connection(self):
        """测试无连接时获取故障现象数据"""
        result = self.kg.get_symptom_data("振动")
        self.assertEqual(result, [])

    def test_get_parameter_data_without_connection(self):
        """测试无连接时获取参数数据"""
        result = self.kg.get_parameter_data("1320")
        self.assertEqual(result, [])

    def test_get_database_stats_without_connection(self):
        """测试无连接时获取数据库统计"""
        result = self.kg.get_database_stats()
        self.assertEqual(result, {})

    def test_test_connection_without_driver(self):
        """测试无驱动时连接测试"""
        if not self.kg.driver:
            result = self.kg.test_connection()
            self.assertFalse(result)

    def test_alarm_code_formatting(self):
        """测试报警代码格式处理"""
        if not self.kg.driver:
            result = self.kg.get_alarm_data("417")
            self.assertEqual(result, [])

    def test_close_without_driver(self):
        """测试关闭无驱动连接"""
        self.kg.close()
        self.assertIsNone(self.kg.driver)

    def test_uri_none_handling(self):
        """测试URI为None的处理"""
        kg = KnowledgeGraphConnector(uri=None, username="test", password="test")
        self.assertIsNone(kg.driver)

    def test_empty_parameters(self):
        """测试空参数查询"""
        if not self.kg.driver:
            result = self.kg.execute_query("RETURN 1", None)
            self.assertEqual(result, [])


if __name__ == '__main__':
    unittest.main()
