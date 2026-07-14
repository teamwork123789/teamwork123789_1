#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 POST /ask 端点 - 问题处理接口

功能说明:
    测试问答接口是否能正确处理用户问题
    验证不同类型问题的处理能力
    注意：需要Neo4j数据库连接才能获得完整答案
"""

import json
import requests

BASE_URL = "http://127.0.0.1:5000"


def test_ask_empty_question():
    """测试空问题"""
    print("=" * 60)
    print("测试: POST /ask - 空问题")
    print("=" * 60)
    
    try:
        response = requests.post(
            f"{BASE_URL}/ask",
            headers={"Content-Type": "application/json"},
            data=json.dumps({"question": ""}),
            timeout=10
        )
        
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 400:
            print("✅ 返回正确的错误状态码")
            data = response.json()
            print(f"错误信息: {data.get('error', '')}")
            if data.get('error') == '问题不能为空':
                print("✅ 错误信息正确")
                return True
            else:
                print("❌ 错误信息不正确")
                return False
        else:
            print(f"❌ 期望状态码400，实际得到{response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        return False


def test_ask_alarm_question():
    """测试报警类问题"""
    print("\n" + "=" * 60)
    print("测试: POST /ask - 报警类问题")
    print("=" * 60)
    
    test_cases = [
        "ALM401报警怎么处理？",
        "FANUC系统显示ALM417怎么办？",
        "报警ALM100是什么意思？"
    ]
    
    all_pass = True
    for question in test_cases:
        try:
            print(f"\n问题: {question}")
            
            response = requests.post(
                f"{BASE_URL}/ask",
                headers={"Content-Type": "application/json"},
                data=json.dumps({"question": question}),
                timeout=15
            )
            
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"返回字段: {list(data.keys())}")
                print(f"意图: {data.get('intent', 'unknown')}")
                print(f"实体: {data.get('entities', [])}")
                print(f"答案预览: {data.get('answer', '')[:100]}...")
                print(f"置信度: {data.get('confidence', 0)}")
                
                # 验证返回结构
                required_fields = ['question', 'answer', 'confidence', 'entities', 'intent']
                missing_fields = [f for f in required_fields if f not in data]
                if missing_fields:
                    print(f"❌ 缺少字段: {missing_fields}")
                    all_pass = False
                else:
                    print("✅ 返回结构正确")
            else:
                print(f"❌ 请求失败，状态码: {response.status_code}")
                all_pass = False
                
        except requests.exceptions.Timeout:
            print("❌ 请求超时（可能Neo4j未连接导致处理缓慢）")
            all_pass = False
        except Exception as e:
            print(f"❌ 发生错误: {e}")
            all_pass = False
    
    if all_pass:
        print("\n🎉 报警类问题测试通过！")
    else:
        print("\n⚠️ 报警类问题测试部分失败")
    
    return all_pass


def test_ask_symptom_question():
    """测试故障现象类问题"""
    print("\n" + "=" * 60)
    print("测试: POST /ask - 故障现象类问题")
    print("=" * 60)
    
    test_cases = [
        "主轴不转的原因？",
        "伺服电机振动怎么办？",
        "主轴温度过高如何解决？"
    ]
    
    all_pass = True
    for question in test_cases:
        try:
            print(f"\n问题: {question}")
            
            response = requests.post(
                f"{BASE_URL}/ask",
                headers={"Content-Type": "application/json"},
                data=json.dumps({"question": question}),
                timeout=15
            )
            
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"意图: {data.get('intent', 'unknown')}")
                print(f"实体: {data.get('entities', [])}")
                print(f"答案预览: {data.get('answer', '')[:100]}...")
            else:
                print(f"❌ 请求失败，状态码: {response.status_code}")
                all_pass = False
                
        except Exception as e:
            print(f"❌ 发生错误: {e}")
            all_pass = False
    
    if all_pass:
        print("\n🎉 故障现象类问题测试通过！")
    else:
        print("\n⚠️ 故障现象类问题测试部分失败")
    
    return all_pass


def test_ask_parameter_question():
    """测试参数类问题"""
    print("\n" + "=" * 60)
    print("测试: POST /ask - 参数类问题")
    print("=" * 60)
    
    test_cases = [
        "参数1320应该设置多少？",
        "参数1825",
        "伺服参数怎么调整？"
    ]
    
    all_pass = True
    for question in test_cases:
        try:
            print(f"\n问题: {question}")
            
            response = requests.post(
                f"{BASE_URL}/ask",
                headers={"Content-Type": "application/json"},
                data=json.dumps({"question": question}),
                timeout=15
            )
            
            print(f"状态码: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"意图: {data.get('intent', 'unknown')}")
                print(f"实体: {data.get('entities', [])}")
                print(f"答案预览: {data.get('answer', '')[:100]}...")
            else:
                print(f"❌ 请求失败，状态码: {response.status_code}")
                all_pass = False
                
        except Exception as e:
            print(f"❌ 发生错误: {e}")
            all_pass = False
    
    if all_pass:
        print("\n🎉 参数类问题测试通过！")
    else:
        print("\n⚠️ 参数类问题测试部分失败")
    
    return all_pass


if __name__ == "__main__":
    print("\n" + "#" * 60)
    print("# CNC数控机床故障诊断系统 - API测试")
    print("#" * 60)
    print("\n测试环境:")
    print(f"  基础URL: {BASE_URL}")
    print(f"  测试类型: POST /ask 问题处理接口")
    print(f"  注意: 需要Neo4j数据库连接才能获得完整答案")
    print("\n" + "-" * 60)
    
    results = []
    results.append(test_ask_empty_question())
    results.append(test_ask_alarm_question())
    results.append(test_ask_symptom_question())
    results.append(test_ask_parameter_question())
    
    print("\n" + "#" * 60)
    if all(results):
        print("# 所有测试通过！")
    else:
        print("# 部分测试失败，请检查Flask应用和Neo4j状态")
    print("#" * 60)