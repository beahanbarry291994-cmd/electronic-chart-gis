"""
电子海图与地理信息系统 - 演示可视化脚本
生成泊位海岸线位置判断的可视化图表
"""

import math
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


def point_on_line(point, line_start, line_end, tolerance=0.001):
    """判断点是否在线段上"""
    x, y = point
    x1, y1 = line_start
    x2, y2 = line_end

    if x1 == x2 and y1 == y2:
        return math.sqrt((x - x1) ** 2 + (y - y1) ** 2) <= tolerance

    line_length = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
    t = ((x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)) / (line_length ** 2)

    if t < 0 or t > 1:
        return False

    projection_x = x1 + t * (x2 - x1)
    projection_y = y1 + t * (y2 - y1)
    distance = math.sqrt((x - projection_x) ** 2 + (y - projection_y) ** 2)

    return distance <= tolerance


def is_berth_on_coastline(berth_data, coastline_data, tolerance=0.001):
    """判断泊位是否在海岸线上"""
    berth_name, berth_x, berth_y = berth_data

    for i in range(len(coastline_data) - 1):
        line_start = (coastline_data[i][0], coastline_data[i][1])
        line_end = (coastline_data[i + 1][0], coastline_data[i + 1][1])

        if point_on_line((berth_x, berth_y), line_start, line_end, tolerance):
            return True, coastline_data[i][2]

    return False, None


def generate_demo_data():
    """生成演示数据"""
    # 青岛港海岸线数据
    coastline_qingdao = [
        (120.3000, 36.0500, "青岛海岸线"),
        (120.3050, 36.0520, "青岛海岸线"),
        (120.3100, 36.0550, "青岛海岸线"),
        (120.3150, 36.0580, "青岛海岸线"),
        (120.3200, 36.0620, "青岛海岸线"),
        (120.3250, 36.0650, "青岛海岸线"),
        (120.3300, 36.0680, "青岛海岸线"),
        (120.3350, 36.0720, "青岛海岸线"),
        (120.3400, 36.0750, "青岛海岸线")
    ]

    # 上海港海岸线数据
    coastline_shanghai = [
        (121.4500, 31.4000, "上海海岸线"),
        (121.4550, 31.4050, "上海海岸线"),
        (121.4600, 31.4100, "上海海岸线"),
        (121.4650, 31.4150, "上海海岸线"),
        (121.4700, 31.4200, "上海海岸线"),
        (121.4750, 31.4250, "上海海岸线")
    ]

    # 测试泊位数据
    berths = [
        ("青岛港1号泊位", 120.3100, 36.0550, True),  # 在海岸线上
        ("青岛港2号泊位", 120.3200, 36.0620, True),  # 在海岸线上
        ("青岛港3号泊位", 120.3500, 36.0800, False),  # 不在海岸线上
        ("上海港1号泊位", 121.4600, 31.4100, True),  # 在海岸线上
        ("上海港2号泊位", 121.4800, 31.4300, False),  # 不在海岸线上
    ]

    return coastline_qingdao, coastline_shanghai, berths


def plot_coastline_detection():
    """绘制海岸线检测示意图"""
    coastline_qingdao, coastline_shanghai, berths = generate_demo_data()

    fig, axes = plt.subplots(1, 2, figsize=(16, 7))

    # 绘制青岛港
    ax1 = axes[0]
    coastline_x = [p[0] for p in coastline_qingdao]
    coastline_y = [p[1] for p in coastline_qingdao]

    ax1.plot(coastline_x, coastline_y, 'b-', linewidth=3, label='海岸线', zorder=2)
    ax1.scatter(coastline_x, coastline_y, c='blue', s=50, zorder=3)

    # 绘制泊位
    for berth in berths[:3]:
        color = 'green' if berth[3] else 'red'
        marker = 'o' if berth[3] else 'x'
        ax1.scatter(berth[1], berth[2], c=color, s=200, marker=marker,
                   edgecolors='black', linewidth=2, zorder=4)
        ax1.annotate(berth[0], (berth[1], berth[2]),
                    xytext=(10, 10), textcoords='offset points',
                    fontsize=9, fontweight='bold',
                    bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7))

    ax1.set_xlabel('经度 (°)', fontsize=12)
    ax1.set_ylabel('纬度 (°)', fontsize=12)
    ax1.set_title('青岛港泊位海岸线位置判断', fontsize=14, fontweight='bold')
    ax1.legend(fontsize=10)
    ax1.grid(True, alpha=0.3)
    ax1.set_aspect('equal')

    # 绘制上海港
    ax2 = axes[1]
    coastline_x = [p[0] for p in coastline_shanghai]
    coastline_y = [p[1] for p in coastline_shanghai]

    ax2.plot(coastline_x, coastline_y, 'b-', linewidth=3, label='海岸线', zorder=2)
    ax2.scatter(coastline_x, coastline_y, c='blue', s=50, zorder=3)

    # 绘制泊位
    for berth in berths[3:]:
        color = 'green' if berth[3] else 'red'
        marker = 'o' if berth[3] else 'x'
        ax2.scatter(berth[1], berth[2], c=color, s=200, marker=marker,
                   edgecolors='black', linewidth=2, zorder=4)
        ax2.annotate(berth[0], (berth[1], berth[2]),
                    xytext=(10, 10), textcoords='offset points',
                    fontsize=9, fontweight='bold',
                    bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7))

    ax2.set_xlabel('经度 (°)', fontsize=12)
    ax2.set_ylabel('纬度 (°)', fontsize=12)
    ax2.set_title('上海港泊位海岸线位置判断', fontsize=14, fontweight='bold')
    ax2.legend(fontsize=10)
    ax2.grid(True, alpha=0.3)
    ax2.set_aspect('equal')

    plt.tight_layout()
    plt.savefig('docs/images/berth_coastline_detection.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("已生成: docs/images/berth_coastline_detection.png")


def plot_algorithm_flowchart():
    """绘制算法流程图"""
    fig, ax = plt.subplots(1, 1, figsize=(12, 8))

    # 定义流程图节点
    nodes = [
        (0.5, 0.9, '开始', 'ellipse'),
        (0.5, 0.75, '获取泊位坐标\n(经度, 纬度)', 'box'),
        (0.5, 0.6, '获取海岸线数据\n(内置 + OpenStreetMap)', 'box'),
        (0.5, 0.45, '遍历海岸线线段', 'box'),
        (0.5, 0.3, '计算点到线段距离', 'box'),
        (0.5, 0.15, '距离 ≤ 容差?', 'diamond'),
        (0.2, 0.0, '在海岸线上', 'box'),
        (0.8, 0.0, '继续遍历', 'box'),
        (0.5, -0.15, '结束', 'ellipse'),
    ]

    # 绘制节点
    for x, y, text, shape in nodes:
        if shape == 'ellipse':
            ellipse = patches.Ellipse((x, y), 0.2, 0.08, facecolor='lightblue', edgecolor='black', linewidth=2)
            ax.add_patch(ellipse)
        elif shape == 'box':
            rect = patches.FancyBboxPatch((x - 0.15, y - 0.04), 0.3, 0.08,
                                         boxstyle='round,pad=0.01',
                                         facecolor='lightyellow', edgecolor='black', linewidth=2)
            ax.add_patch(rect)
        elif shape == 'diamond':
            diamond = patches.RegularPolygon((x, y), 4, radius=0.06,
                                            facecolor='lightgreen', edgecolor='black', linewidth=2)
            ax.add_patch(diamond)

        ax.text(x, y, text, ha='center', va='center', fontsize=9, fontweight='bold')

    # 绘制箭头
    arrows = [
        (0.5, 0.86, 0.5, 0.79),  # 开始 -> 获取泊位
        (0.5, 0.71, 0.5, 0.64),  # 获取泊位 -> 获取海岸线
        (0.5, 0.56, 0.5, 0.49),  # 获取海岸线 -> 遍历
        (0.5, 0.41, 0.5, 0.34),  # 遍历 -> 计算距离
        (0.5, 0.26, 0.5, 0.19),  # 计算距离 -> 判断
        (0.35, 0.15, 0.25, 0.04),  # 判断 -> 在海岸线上
        (0.65, 0.15, 0.75, 0.04),  # 判断 -> 继续遍历
        (0.8, -0.04, 0.55, -0.11),  # 继续遍历 -> 结束
        (0.2, -0.04, 0.45, -0.11),  # 在海岸线上 -> 结束
    ]

    for x1, y1, x2, y2 in arrows:
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle='->', color='black', lw=2))

    # 添加判断结果标签
    ax.text(0.25, 0.08, '是', fontsize=10, color='green', fontweight='bold')
    ax.text(0.65, 0.08, '否', fontsize=10, color='red', fontweight='bold')

    ax.set_xlim(0, 1)
    ax.set_ylim(-0.25, 1)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title('泊位海岸线位置判断算法流程图', fontsize=16, fontweight='bold', pad=20)

    plt.tight_layout()
    plt.savefig('docs/images/algorithm_flowchart.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("已生成: docs/images/algorithm_flowchart.png")


def plot_tolerance_demo():
    """绘制容差检测示意图"""
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))

    tolerances = [0.0005, 0.001, 0.002]
    tolerance_labels = ['小容差 (50m)', '标准容差 (100m)', '大容差 (200m)']

    coastline = [
        (120.3000, 36.0500),
        (120.3050, 36.0520),
        (120.3100, 36.0550),
        (120.3150, 36.0580),
        (120.3200, 36.0620),
    ]

    # 测试点
    test_points = [
        (120.3100, 36.0550, "在海岸线上"),
        (120.3100, 36.0560, "接近海岸线"),
        (120.3100, 36.0580, "远离海岸线"),
    ]

    for idx, (tolerance, label) in enumerate(zip(tolerances, tolerance_labels)):
        ax = axes[idx]

        # 绘制海岸线
        coastline_x = [p[0] for p in coastline]
        coastline_y = [p[1] for p in coastline]
        ax.plot(coastline_x, coastline_y, 'b-', linewidth=3, label='海岸线')

        # 绘制容差范围
        for i in range(len(coastline) - 1):
            x1, y1 = coastline[i]
            x2, y2 = coastline[i + 1]

            # 计算线段法向量
            dx = x2 - x1
            dy = y2 - y1
            length = math.sqrt(dx**2 + dy**2)

            if length > 0:
                nx = -dy / length
                ny = dx / length

                # 绘制容差区域
                polygon_x = [x1 + nx*tolerance, x2 + nx*tolerance,
                            x2 - nx*tolerance, x1 - nx*tolerance, x1 + nx*tolerance]
                polygon_y = [y1 + ny*tolerance, y2 + ny*tolerance,
                            y2 - ny*tolerance, y1 - ny*tolerance, y1 + ny*tolerance]
                ax.fill(polygon_x, polygon_y, alpha=0.2, color='blue')

        # 绘制测试点
        for point in test_points:
            x, y, desc = point
            is_on = is_berth_on_coastline(("test", x, y),
                                         [(p[0], p[1], "海岸线") for p in coastline],
                                         tolerance)
            color = 'green' if is_on else 'red'
            ax.scatter(x, y, c=color, s=150, edgecolors='black', linewidth=2, zorder=5)
            ax.annotate(f'{desc}\n({x}, {y})', (x, y),
                       xytext=(15, 15), textcoords='offset points',
                       fontsize=8, fontweight='bold',
                       bbox=dict(boxstyle='round,pad=0.3', facecolor='lightyellow', alpha=0.8))

        ax.set_xlabel('经度 (°)', fontsize=10)
        ax.set_ylabel('纬度 (°)', fontsize=10)
        ax.set_title(f'{label}\n(tolerance={tolerance})', fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.set_aspect('equal')

        # 添加图例
        from matplotlib.lines import Line2D
        legend_elements = [
            Line2D([0], [0], color='blue', linewidth=3, label='海岸线'),
            Line2D([0], [0], marker='o', color='w', markerfacecolor='green',
                  markersize=10, label='在海岸线上'),
            Line2D([0], [0], marker='o', color='w', markerfacecolor='red',
                  markersize=10, label='不在海岸线上'),
        ]
        ax.legend(handles=legend_elements, loc='upper left', fontsize=8)

    plt.tight_layout()
    plt.savefig('docs/images/tolerance_demo.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("已生成: docs/images/tolerance_demo.png")


def plot_dual_source_comparison():
    """绘制双数据源对比图"""
    fig, ax = plt.subplots(1, 1, figsize=(12, 8))

    # 内置数据 - 青岛港海岸线
    coastline_builtin = [
        (120.3000, 36.0500),
        (120.3050, 36.0520),
        (120.3100, 36.0550),
        (120.3150, 36.0580),
        (120.3200, 36.0620),
        (120.3250, 36.0650),
        (120.3300, 36.0680),
        (120.3350, 36.0720),
        (120.3400, 36.0750)
    ]

    # 模拟 OpenStreetMap 数据 (略有偏差)
    coastline_osm = [
        (120.3002, 36.0502),
        (120.3052, 36.0522),
        (120.3102, 36.0552),
        (120.3152, 36.0582),
        (120.3202, 36.0622),
        (120.3252, 36.0652),
        (120.3302, 36.0682),
        (120.3352, 36.0722),
        (120.3402, 36.0752)
    ]

    # 绘制内置数据
    builtin_x = [p[0] for p in coastline_builtin]
    builtin_y = [p[1] for p in coastline_builtin]
    ax.plot(builtin_x, builtin_y, 'b-', linewidth=3, label='内置数据', marker='o', markersize=8)

    # 绘制 OpenStreetMap 数据
    osm_x = [p[0] for p in coastline_osm]
    osm_y = [p[1] for p in coastline_osm]
    ax.plot(osm_x, osm_y, 'r--', linewidth=3, label='OpenStreetMap数据', marker='s', markersize=8)

    # 绘制测试泊位
    test_berths = [
        (120.3100, 36.0550, "青岛港1号泊位"),
        (120.3200, 36.0620, "青岛港2号泊位"),
        (120.3300, 36.0680, "青岛港3号泊位"),
    ]

    for x, y, name in test_berths:
        # 检查是否在两条海岸线上
        on_builtin = is_berth_on_coastline(("test", x, y),
                                          [(p[0], p[1], "builtin") for p in coastline_builtin])
        on_osm = is_berth_on_coastline(("test", x, y),
                                      [(p[0], p[1], "osm") for p in coastline_osm])

        if on_builtin or on_osm:
            color = 'green'
            status = '在海岸线上'
        else:
            color = 'red'
            status = '不在海岸线上'

        ax.scatter(x, y, c=color, s=200, edgecolors='black', linewidth=2, zorder=5)
        ax.annotate(f'{name}\n{status}', (x, y),
                   xytext=(15, 15), textcoords='offset points',
                   fontsize=10, fontweight='bold',
                   bbox=dict(boxstyle='round,pad=0.3', facecolor='lightyellow', alpha=0.9))

    ax.set_xlabel('经度 (°)', fontsize=12)
    ax.set_ylabel('纬度 (°)', fontsize=12)
    ax.set_title('双数据源验证机制示意图\n(内置数据 + OpenStreetMap)', fontsize=14, fontweight='bold')
    ax.legend(fontsize=12, loc='upper left')
    ax.grid(True, alpha=0.3)
    ax.set_aspect('equal')

    # 添加说明文本
    explanation = """
    双数据源验证机制:
    1. 内置数据: 中国主要港口海岸线数据
    2. OpenStreetMap: 通过Overpass API获取真实海岸线
    3. 验证逻辑: 任一数据源判断为在海岸线上即认为在海岸线上
    """
    ax.text(0.02, 0.98, explanation, transform=ax.transAxes, fontsize=9,
            verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    plt.tight_layout()
    plt.savefig('docs/images/dual_source_comparison.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("已生成: docs/images/dual_source_comparison.png")


if __name__ == "__main__":
    import os
    os.makedirs('docs/images', exist_ok=True)

    print("生成电子海图与地理信息系统演示图片...")
    print("=" * 50)

    plot_coastline_detection()
    plot_algorithm_flowchart()
    plot_tolerance_demo()
    plot_dual_source_comparison()

    print("=" * 50)
    print("所有图片生成完成!")
