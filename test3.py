import math
import requests
import json
from typing import List, Tuple, Optional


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
        line_start = (coastline_data[i][0], coastline_data[i][1])
        line_end = (coastline_data[i + 1][0], coastline_data[i + 1][1])

        if point_on_line((berth_x, berth_y), line_start, line_end, tolerance):
            return True, coastline_data[i][2] if len(coastline_data[i]) > 2 else "海岸线"

    return False, None


def parse_berth_input(berth_input):
    """
    解析泊位输入数据
    格式: 泊位名称,经度,纬度
    """
    parts = berth_input.split(',')
    if len(parts) != 3:
        raise ValueError("泊位数据格式错误，应为: 泊位名称,经度,纬度")

    name = parts[0].strip()
    try:
        lon = float(parts[1].strip())
        lat = float(parts[2].strip())
    except ValueError:
        raise ValueError("经纬度格式错误，应为数字")

    return name, lon, lat


def parse_coastline_input(coastline_input):
    """
    解析海岸线输入数据
    格式: 海岸线名称,经度1,纬度1;经度2,纬度2;...
    """
    parts = coastline_input.split(',', 1)  # 分割出海岸线名称和坐标部分
    if len(parts) < 2:
        raise ValueError("海岸线数据格式错误，应为: 海岸线名称,经度1,纬度1;经度2,纬度2;...")

    coastline_name = parts[0].strip()
    coordinates_str = parts[1].strip()

    # 分割各个坐标点
    coordinate_pairs = coordinates_str.split(';')
    coastline_points = []

    for pair in coordinate_pairs:
        coords = pair.split(',')
        if len(coords) != 2:
            raise ValueError(f"坐标点格式错误: {pair}")

        try:
            lon = float(coords[0].strip())
            lat = float(coords[1].strip())
            coastline_points.append((lon, lat, coastline_name))
        except ValueError:
            raise ValueError(f"坐标值格式错误: {pair}")

    if len(coastline_points) < 2:
        raise ValueError("海岸线至少需要2个坐标点")

    return coastline_points


def get_shipxy_berth_data(api_key, mmsi):
    """
    从船讯网获取船舶位置作为泊位数据
    """
    try:
        url = f"https://api.shipxy.com/apicall/v3/GetSingleShip?key={api_key}&mmsi={mmsi}"
        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 0 and data.get('data'):
                ship_data = data['data']
                ship_name = ship_data.get('cname', ship_data.get('name', '未知船舶'))
                lon = ship_data.get('lon', 0)
                lat = ship_data.get('lat', 0)
                return f"{ship_name}泊位", float(lon), float(lat)

        print(f"船讯网API返回错误: {data.get('message', '未知错误')}")
        return None
    except Exception as e:
        print(f"船讯网API调用失败: {e}")
        return None


def get_shipxy_coastline_data(api_key, area):
    """
    从船讯网获取海岸线数据（示例函数，实际需要根据船讯网API调整）
    """
    # 注意：船讯网API文档中没有直接的海岸线数据接口
    # 这里只是一个示例，实际使用时需要根据船讯网提供的具体API调整
    try:
        # 假设的API端点，需要根据实际情况修改
        url = f"https://api.shipxy.com/apicall/v3/GetCoastline?key={api_key}&area={area}"
        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            data = response.json()
            # 解析海岸线数据，需要根据实际API响应结构调整
            coastline_points = []
            # 这里假设API返回的是GeoJSON格式
            for feature in data.get('features', []):
                if feature['geometry']['type'] == 'LineString':
                    for coord in feature['geometry']['coordinates']:
                        coastline_points.append((coord[0], coord[1], area))
            return coastline_points

        return None
    except Exception as e:
        print(f"获取海岸线数据失败: {e}")
        return None


def main():
    """
    主函数 - 按照指定格式判断泊位是否在海岸线上
    """
    print("泊位海岸线位置判断程序")
    print("=" * 40)

    # 选择数据输入方式
    print("请选择数据输入方式:")
    print("1. 手动输入泊位和海岸线数据")
    print("2. 使用船讯网API获取数据")

    choice = input("请选择(1/2): ").strip()

    if choice == "2":
        # 使用船讯网API获取数据
        api_key = "568038d6988b466d946b65de33780b75"  # 你的API密钥

        # 获取泊位数据
        mmsi = input("请输入船舶MMSI(9位数字): ").strip()
        berth_data = get_shipxy_berth_data(api_key, mmsi)

        if not berth_data:
            print("无法从船讯网获取泊位数据，请使用手动输入")
            return

        # 获取海岸线数据
        area = input("请输入海岸线区域: ").strip()
        coastline_data = get_shipxy_coastline_data(api_key, area)

        if not coastline_data:
            print("无法从船讯网获取海岸线数据，请使用手动输入")
            return

    else:
        # 手动输入数据
        print("\n请输入泊位数据 (格式: 泊位名称,经度,纬度)")
        berth_input = input().strip()

        try:
            berth_data = parse_berth_input(berth_input)
        except ValueError as e:
            print(f"输入错误: {e}")
            return

        print("\n请输入海岸线数据 (格式: 海岸线名称,经度1,纬度1;经度2,纬度2;...)")
        coastline_input = input().strip()

        try:
            coastline_data = parse_coastline_input(coastline_input)
        except ValueError as e:
            print(f"输入错误: {e}")
            return

    # 判断泊位是否在海岸线上
    tolerance = 0.001  # 容差，可根据实际情况调整
    is_on_coastline, coastline_name = is_berth_on_coastline(berth_data, coastline_data, tolerance)

    # 按照指定格式输出结果
    berth_name = berth_data[0]
    if is_on_coastline:
        print(f"{berth_name}在{coastline_name}上")
    else:
        print(f"{berth_name}不在海岸线上")


# 测试用例
def test_cases():
    """
    测试用例，验证程序功能
    """
    print("运行测试用例...")
    print("=" * 40)

    # 测试用例1: 泊位在海岸线上
    berth_data1 = ("青岛港1号泊位", 120.3158, 36.0671)
    coastline_data1 = [
        (120.3000, 36.0500, "青岛海岸线"),
        (120.3100, 36.0600, "青岛海岸线"),
        (120.3200, 36.0700, "青岛海岸线")
    ]

    is_on_coastline1, coastline_name1 = is_berth_on_coastline(berth_data1, coastline_data1)
    if is_on_coastline1:
        print(f"{berth_data1[0]}在{coastline_name1}上")
    else:
        print(f"{berth_data1[0]}不在海岸线上")

    # 测试用例2: 泊位不在海岸线上
    berth_data2 = ("青岛港2号泊位", 120.3500, 36.1000)
    coastline_data2 = [
        (120.3000, 36.0500, "青岛海岸线"),
        (120.3100, 36.0600, "青岛海岸线"),
        (120.3200, 36.0700, "青岛海岸线")
    ]

    is_on_coastline2, coastline_name2 = is_berth_on_coastline(berth_data2, coastline_data2)
    if is_on_coastline2:
        print(f"{berth_data2[0]}在{coastline_name2}上")
    else:
        print(f"{berth_data2[0]}不在海岸线上")


if __name__ == "__main__":
    # 运行测试用例
    # test_cases()

    # 运行主程序
    main()