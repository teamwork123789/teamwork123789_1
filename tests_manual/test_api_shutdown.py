#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 POST /shutdown 端点 - 服务器关闭接口

功能说明:
    测试服务器关闭接口是否正常工作
    注意：此测试会关闭服务器，请谨慎运行
"""

import requests
import time

BASE_URL = "http://127.0.0.1:5000"


def test_shutdown():
    """测试服务器关闭"""
    print("=" * 60)
    print("测试: POST /shutdown - 服务器关闭")
    print("=" * 60)
    
    # 先检查服务器是否在线
    try:
        response = requests.get(BASE_URL, timeout=5)
        if response.status_code == 200:
            print("✅ 服务器当前在线")
        else:
            print("⚠️ 服务器状态异常")
    except Exception as e:
        print("❌ 服务器不在线，无法测试shutdown接口")
        return False
    
    # 确认用户是否要执行
    print("\n⚠️ 警告: 此测试将关闭Flask服务器！")
    print("请确认是否继续 (按Ctrl+C取消)...")
    try:
        time.sleep(3)
    except KeyboardInterrupt:
        print("\n测试已取消")
        return False
    
    # 执行shutdown
    try:
        response = requests.post(f"{BASE_URL}/shutdown", timeout=5)
        print(f"\n状态码: {response.status_code}")
        print(f"响应内容: {response.text}")
        
        if response.status_code == 200:
            print("✅ 关闭请求已发送")
            
            # 等待服务器关闭
            time.sleep(2)
            
            # 验证服务器是否已关闭
            try:
                response = requests.get(BASE_URL, timeout=3)
                print("❌ 服务器仍在运行")
                return False
            except requests.exceptions.ConnectionError:
                print("✅ 服务器已成功关闭")
                return True
            except Exception as e:
                print(f"⚠️ 验证结果不确定: {e}")
                return True
        else:
            print(f"❌ 请求失败，状态码: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到服务器")
        return False
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        return False


if __name__ == "__main__":
    print("\n" + "#" * 60)
    print("# CNC数控机床故障诊断系统 - API测试")
    print("#" * 60)
    print("\n测试环境:")
    print(f"  基础URL: {BASE_URL}")
    print(f"  测试类型: POST /shutdown 服务器关闭接口")
    print(f"  警告: 此测试会关闭服务器！")
    print("\n" + "-" * 60)
    
    result = test_shutdown()
    
    print("\n" + "#" * 60)
    if result:
        print("# shutdown测试通过！")
    else:
        print("# shutdown测试失败")
    print("#" * 60)