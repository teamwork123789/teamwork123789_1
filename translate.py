from py2neo import Graph, Node, Relationship

# 连接到Neo4j数据库
graph = Graph("bolt://localhost:7687", auth=("neo4j", "password"))

# 1. 电源类故障
power_failures = [
    ("电源无法接通", "系统面板无任何显示，PIL（电源）指示灯不亮", "外部总电源未送达、输入单元继电器未吸合、电源单元内部熔断器熔断"),
    ("电源模块报警", "系统显示特定报警代码，如ALM950、ALM401，ALM灯亮", "ALM950：+24E保险熔断、ALM401：伺服驱动未准备就绪、电源模块过压过流"),
    ("电压异常", "系统反复重启、CRT闪烁、参数丢失", "输入电压过高或过低、电源模块稳压电路故障、电网干扰大"),
    ("电池故障", "开机出现电池报警，机床参数、PMC程序、刀补数据丢失", "电池电压过低或耗尽、电池连接线断路、存储器板损坏")
]

# 2. 伺服驱动系统故障
servo_failures = [
    ("伺服不准备", "系统报警'VRDY OFF'或'伺服未就绪'，轴无法移动", "伺服驱动器主回路未接通、驱动器内部控制电路故障、准备信号传输中断"),
    ("伺服过载/过流", "报警ALM04（FANUC），驱动器显示过流代码", "机械侧阻力过大、电动机绝缘不良、功率模块损坏"),
    ("伺服反馈异常", "报警ALM90/91（断线），ALM36（脉冲编码器报警）", "反馈电缆断线、编码器本身损坏、驱动器反馈接口电路故障"),
    ("伺服振动/噪声", "机床在移动或停止时发出异响，加工表面有振纹", "速度环/位置环增益过高、联轴器松动、负载惯量比设置不当"),
    ("位置偏差过大", "报警ALM090/091（FANUC），轴移动时跟随误差超限", "移动阻力过大、伺服电动机扭矩不足、位置环增益设置过低")
]

# 3. 机械与运动控制故障
mechanical_failures = [
    ("坐标轴不动", "JOG、手轮、自动方式下坐标轴均不移动，无报警", "使能条件不满足、互锁生效、进给倍率为0%"),
    ("回参考点失败", "无法找到参考点，通常伴随超程报警", "减速挡块问题、零脉冲丢失、参考点参数设置错误"),
    ("超程报警", "显示+X, -X等超程报警，轴无法向该方向移动", "机床超出软件限位、压到硬件限位开关、限位开关损坏"),
    ("换刀装置故障", "刀库不转、换刀臂不动作、刀号错误、掉刀", "PLC逻辑错误、传感器失效、气压/液压不足、机械手卡死"),
    ("主轴故障", "主轴不转、转速不稳、定向不准、出现报警", "驱动器报警、PLC条件不满足、机械传动问题")
]

# 4. 通信与I/O故障
communication_failures = [
    ("I/O模块无响应", "机床操作面板按键失灵，部分功能失效", "I/O模块供电丢失、模块硬件损坏、总线通信中断、地址配置冲突"),
    ("通信中断", "系统报警'DP通信失败'、'380500'，驱动器或I/O站丢失", "通信电缆断线、终端电阻未设置、站地址设置重复、电磁干扰"),
    ("程序传输失败", "无法通过RS232接口输入/输出程序，报警ALM085/086", "通信参数不一致、电缆接线错误、计算机软件设置问题")
]

# 5. 显示与操作面板故障
display_failures = [
    ("CRT无显示", "系统启动后，CRT或LCD屏幕无任何显示，但系统可能已运行", "显示单元供电故障、视频信号线未连接、背光板损坏"),
    ("操作面板失灵", "部分或全部按键无反应，指示灯不亮", "面板供电异常、按键膜片损坏、连接电缆故障"),
    ("MDI键盘故障", "字符无法输入，特定按键无效或连击", "键盘薄膜电路老化、键盘控制器芯片故障、连接接口接触不良")
]

# 6. 软件与参数故障
software_failures = [
    ("参数丢失/混乱", "开机出现多种异常报警，功能错乱，坐标轴运动异常", "备份电池失效、误操作修改参数、存储器板硬件故障"),
    ("PLC程序错误", "机床逻辑动作混乱，如润滑不停、换刀中断，但无NC报警", "PLC用户程序逻辑错误、PLC修改后未正确激活、接口地址配置错误"),
    ("系统死机/启动失败", "系统在启动画面卡住，或运行时无规律死机", "系统软件文件损坏、硬件模块故障、外部干扰")
]

# 7. 其他常见故障
other_failures = [
    ("急停无法解除", "按下急停按钮后，无法复位，系统显示'EMG'或'NOT READY'", "急停开关未复位、驱动器就绪信号未返回、安全条件未满足"),
    ("冷却/润滑系统异常", "系统报警'润滑压力低'、'冷却电机过载'", "电动机过载保护器跳闸、液压泵损坏、传感器失灵、过滤器堵塞"),
    ("液压/气动系统故障", "主轴松/紧刀失败，刀库/换刀臂动作缓慢或无力", "系统压力不足、电磁阀线圈烧毁、气缸密封圈损坏")
]

# 所有故障类型的完整列表
all_failure_types = [
    ("电源类故障", power_failures),
    ("伺服驱动系统故障", servo_failures),
    ("机械与运动控制故障", mechanical_failures),
    ("通信与I/O故障", communication_failures),
    ("显示与操作面板故障", display_failures),
    ("软件与参数故障", software_failures),
    ("其他常见故障", other_failures)
]

# 遍历所有故障类型
for category_name, failures in all_failure_types:
    # 创建故障类别节点
    category_node = Node("FailureCategory", name=category_name)
    graph.create(category_node)

    # 遍历该类别下的每个故障
    for failure in failures:
        fault_type, fault_phenomenon, fault_reason = failure

        # 创建故障节点
        fault_node = Node("Fault", type=fault_type, phenomenon=fault_phenomenon, reason=fault_reason)

        # 创建与类别的关系
        has_fault_category = Relationship(category_node, "HAS_FAULT", fault_node)

        # 存入图数据库
        graph.create(fault_node)
        graph.create(has_fault_category)

# 查询图数据库：查看所有类别及其对应的故障信息
query = """
MATCH (c:FailureCategory)-[:HAS_FAULT]->(f:Fault)
RETURN c.name AS category, f.type AS fault_type, f.phenomenon AS phenomenon, f.reason AS reason
"""
result = graph.run(query)

# 打印查询结果
for record in result:
    print(f"类别: {record['category']}")
    print(f"  故障类型: {record['fault_type']}")
    print(f"  现象: {record['phenomenon']}")
    print(f"  原因: {record['reason']}")
    print("  " + "-" * 50)
