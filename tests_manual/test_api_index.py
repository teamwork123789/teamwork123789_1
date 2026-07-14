#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 GET / 端点 - 主页面渲染

功能说明:
    测试Web应用首页是否能正常访问和渲染
    验证静态资源（CSS、JS）是否可访问
"""

import requests

BASE_URL = "http://127.0.0.1:5000"


def test_index_page():
    """测试主页面"""
    print("=" * 60)
    print("测试: GET / 主页面")
    print("=" * 60)
    
    try:
        response = requests.get(BASE_URL, timeout=10)
        
        print(f"状态码: {response.status_code}")
        print(f"响应长度: {len(response.text)} 字节")
        
        if response.status_code == 200:
            # 验证页面内容
            checks = [
                ('标题', 'CNC数控机床故障诊断系统' in response.text),
                ('问题表单', 'questionForm' in response.text),
                ('聊天历史', 'chatHistory' in response.text),
                ('知识图谱', 'knowledgeGraph' in response.text),
                ('快速提问', 'quickQuestion' in response.text),
                ('CSS资源', 'style.css' in response.text),
                ('JS资源', 'script.js' in response.text),
                ('ECharts', 'echarts' in response.text)
            ]
            
            print("\n页面内容检查:")
            all_pass = True
            for check_name, passed in checks:
                status = "✅" if passed else "❌"
                print(f"  {status} {check_name}: {'通过' if passed else '失败'}")
                if not passed:
                    all_pass = False
            
            if all_pass:
                print("\n🎉 主页面测试通过！")
            else:
                print("\n⚠️ 主页面测试部分失败")
                
            return True
        else:
            print(f"❌ 请求失败，状态码: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到服务器，请确保Flask应用正在运行")
        return False
    except requests.exceptions.Timeout:
        print("❌ 请求超时")
        return False
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        return False


def test_static_files():
    """测试静态资源文件"""
    print("\n" + "=" * 60)
    print("测试: 静态资源文件")
    print("=" * 60)
    
    static_files = [
        '/static/style.css',
        '/static/script.js'
    ]
    
    all_pass = True
    for path in static_files:
        try:
            response = requests.get(f"{BASE_URL}{path}", timeout=5)
            status = "✅" if response.status_code == 200 else "❌"
            print(f"  {status} {path}: {response.status_code}")
            if response.status_code != 200:
                all_pass = False
        except Exception as e:
            print(f"  ❌ {path}: 无法访问 - {e}")
            all_pass = False
    
    if all_pass:
        print("\n🎉 静态资源测试通过！")
    else:
        print("\n⚠️ 静态资源测试部分失败")
    
    return all_pass


if __name__ == "__main__":
    print("\n" + "#" * 60)
    print("# CNC数控机床故障诊断系统 - API测试")
    print("#" * 60)
    print("\n测试环境:")
    print(f"  基础URL: {BASE_URL}")
    print(f"  测试类型: GET / 主页面 + 静态资源")
    print("\n" + "-" * 60)
    
    results = []
    results.append(test_index_page())
    results.append(test_static_files())
    
    print("\n" + "#" * 60)
    if all(results):
        print("# 所有测试通过！")
    else:
        print("# 部分测试失败，请检查Flask应用状态")
    print("#" * 60)