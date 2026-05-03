import math


def point_on_line(point, line_start, line_end, tolerance=0.001):
    """
    判断点是否在线段上（考虑容差）
    """
    x, y = point
    x1, y1 = line_start
    x2, y2 = line_end

    # 计算点到线段的距离
    if x1 == x2 and y1 == y2:  # 线段是一个点
        return math.sqrt((x - x1) ** 2 + (y - y1) ** 2) <= tolerance

    # 线段长度
    line_length = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

    # 计算投影比例
    t = ((x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)) / (line_length ** 2)

    if t < 0 or t > 1:
        return False  # 投影点不在线段上

    # 计算投影点坐标
    projection_x = x1 + t * (x2 - x1)
    projection_y = y1 + t * (y2 - y1)

    # 计算实际距离
    distance = math.sqrt((x - projection_x) ** 2 + (y - projection_y) ** 2)

    return distance <= tolerance


def is_berth_on_coastline(berth_data, coastline_data, tolerance=0.001):
    """
    判断泊位是否在海岸线上
    """
    berth_name, berth_x, berth_y = berth_data

    # 遍历海岸线的所有线段
    for i in range(len(coastline_data) - 1):
        line_start = coastline_data[i]
        line_end = coastline_data[i + 1]

        if point_on_line((berth_x, berth_y), line_start, line_end, tolerance):
            return True, coastline_data[0][2] if len(coastline_data[0]) > 2 else "海岸线"

    return False, None


def read_berth_data():
    """
    读取泊位数据
    格式：泊位名称,经度,纬度
    """
    print("请输入泊位数据（格式：泊位名称,经度,纬度）：")
    while True:
        try:
            data = input().strip()
            if data:
                parts = data.split(',')
                if len(parts) == 3:
                    name = parts[0].strip()
                    x = float(parts[1])
                    y = float(parts[2])
                    return name, x, y
            print("输入格式错误，请重新输入（格式：泊位名称,经度,纬度）：")
        except ValueError:
            print("坐标格式错误，请重新输入：")


def read_coastline_data():
    """
    读取海岸线数据
    格式：经度,纬度[,海岸线名称]
    """
    print("请输入海岸线数据（每行一个点，格式：经度,纬度[,海岸线名称]，空行结束输入）：")
    coastline = []
    coastline_name = None

    while True:
        try:
            line = input().strip()
            if not line:
                break

            parts = line.split(',')
            if len(parts) >= 2:
                x = float(parts[0])
                y = float(parts[1])
                # 如果有海岸线名称，使用第一个点的名称
                if len(parts) >= 3 and coastline_name is None:
                    coastline_name = parts[2].strip()
                coastline.append((x, y))
        except ValueError:
            print("坐标格式错误，请重新输入该点：")

    return coastline, coastline_name


def load_sample_data():
    """
    加载示例数据（用于测试）
    """
    # 示例泊位数据
    berth_data = ("青岛港1号泊位", 120.3158, 36.0671)

    # 示例海岸线数据（青岛海岸线片段）
    coastline_data = [
        (120.3000, 36.0500, "青岛海岸线"),
        (120.3100, 36.0600, "青岛海岸线"),
        (120.3200, 36.0700, "青岛海岸线"),
        (120.3300, 36.0750, "青岛海岸线"),
        (120.3400, 36.0800, "青岛海岸线")
    ]

    return berth_data, coastline_data


def main():
    """
    主函数
    """
    print("泊位海岸线位置判断程序")
    print("=" * 40)

    # 选择数据输入方式
    print("请选择数据输入方式：")
    print("1. 手动输入数据")
    print("2. 使用示例数据")

    choice = input("请选择(1/2): ").strip()

    if choice == "2":
        # 使用示例数据
        berth_data, coastline_data = load_sample_data()
        coastline_name = coastline_data[0][2]
        # 移除海岸线名称，只保留坐标
        coastline_coords = [(x, y) for x, y, _ in coastline_data]
    else:
        # 手动输入数据
        berth_data = read_berth_data()
        coastline_coords, coastline_name = read_coastline_data()

    if len(coastline_coords) < 2:
        print("海岸线数据至少需要2个点")
        return

    # 设置容差（可根据实际情况调整）
    tolerance = 0.001  # 约100米精度

    # 判断泊位是否在海岸线上
    is_on_coastline, found_coastline_name = is_berth_on_coastline(
        berth_data, coastline_coords, tolerance
    )

    # 输出结果
    berth_name = berth_data[0]
    if is_on_coastline:
        coast_name = found_coastline_name or coastline_name or "海岸线"
        print(f"{berth_name}在{coast_name}上")
    else:
        print(f"{berth_name}不在海岸线上")


if __name__ == "__main__":
    main()