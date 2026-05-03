import math
import requests
import json
from typing import List, Tuple, Optional


class ShipXYAPIClient:
    """
    船讯网API客户端
    使用单船位置查询接口获取泊位坐标
    """

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.shipxy.com/apicall/v3"

    def get_ship_position(self, mmsi: str) -> Optional[Tuple[str, float, float]]:
        """
        使用单船位置查询接口获取船舶位置
        MMSI: 船舶的唯一识别码（9位数字）
        """
        # 步骤1: 拼接URL (严格按照文档格式)
        endpoint = "GetSingleShip"
        # 注意：根据官方文档，参数名是'key'，且与mmsi一同传递
        url = f"{self.base_url}/{endpoint}?key={self.api_key}&mmsi={mmsi}"
        print(f"请求URL: {url}")

        try:
            # 步骤2: 发送请求并接收数据
            print("发送API请求...")
            response = requests.get(url, timeout=30)
            response.raise_for_status()  # 检查HTTP请求是否成功

            data = response.json()
            print("完整API响应:", json.dumps(data, indent=2, ensure_ascii=False))

            # 步骤3: 解析和处理数据
            return self.parse_and_process_berth_data(data)

        except requests.exceptions.RequestException as e:
            print(f"网络请求失败: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"JSON解析失败: {e}")
            return None

    def parse_and_process_berth_data(self, data: dict) -> Optional[Tuple[str, float, float]]:
        """
        解析船舶位置数据
        返回: (船舶/泊位名称, 经度, 纬度)
        """
        if not data:
            print("API返回数据为空")
            return None

        try:
            # 重点检查API返回状态码
            api_status = data.get('status')
            api_message = data.get('message', '无额外错误信息')
            print(f"API返回状态: {api_status}, 消息: {api_message}")

            # 状态码非0，表示接口返回错误
            if api_status != 0:
                print(f"船讯网API返回明确错误，状态码: {api_status}。请根据状态码含义排查。")
                return None

            # 解析船舶数据
            ship_data = data.get('data', {})
            if not ship_data:
                print("API返回的'data'字段为空，未找到船舶数据。")
                return None

            # 提取船舶信息
            ship_name = ship_data.get('ship_name') or ship_data.get('name', '未知船舶')

            # 关键修改：船讯网API返回的经度字段是'lng'而不是'lon'
            longitude = ship_data.get('lng')  # 船讯网使用'lng'表示经度
            latitude = ship_data.get('lat')  # 纬度字段保持不变

            # 检查经纬度是否存在且有效
            if longitude is None or latitude is None:
                print(f"经纬度数据缺失。经度字段: {longitude}, 纬度字段: {latitude}")
                # 尝试其他可能的字段名
                longitude = ship_data.get('lon') or ship_data.get('longitude')
                if longitude is None:
                    print("尝试其他经度字段名也失败")
                    return None

            # 尝试转换为浮点数
            try:
                lon_float = float(longitude)
                lat_float = float(latitude)
            except (TypeError, ValueError) as e:
                print(f"经纬度格式转换错误: {e}。原始经度: {longitude}, 原始纬度: {latitude}")
                return None

            # 检查经纬度是否为0或明显无效值
            if lon_float == 0.0 and lat_float == 0.0:
                print("警告：获取到的经纬度均为0，这通常表示数据无效或船舶未开启AIS设备。")
            elif lon_float == 0.0:
                print("警告：获取到的经度为0，数据可能异常。")

            print(f"解析到船舶: {ship_name}, 经度: {lon_float}, 纬度: {lat_float}")
            return (f"{ship_name}泊位", lon_float, lat_float)

        except Exception as e:
            print(f"数据解析处理过程中发生未知错误: {e}")
            import traceback
            traceback.print_exc()
            return None


class CoastlineDataProvider:
    """
    海岸线数据提供者
    同时使用内置海岸线数据和OpenStreetMap数据进行双重判断
    """

    def __init__(self):
        # 内置中国主要港口的海岸线数据
        self.coastline_data = {
            "青岛港": [
                (120.3000, 36.0500, "青岛海岸线"),
                (120.3050, 36.0520, "青岛海岸线"),
                (120.3100, 36.0550, "青岛海岸线"),
                (120.3150, 36.0580, "青岛海岸线"),
                (120.3200, 36.0620, "青岛海岸线"),
                (120.3250, 36.0650, "青岛海岸线"),
                (120.3300, 36.0680, "青岛海岸线"),
                (120.3350, 36.0720, "青岛海岸线"),
                (120.3400, 36.0750, "青岛海岸线")
            ],
            "上海港": [
                (121.4500, 31.4000, "上海海岸线"),
                (121.4550, 31.4050, "上海海岸线"),
                (121.4600, 31.4100, "上海海岸线"),
                (121.4650, 31.4150, "上海海岸线"),
                (121.4700, 31.4200, "上海海岸线"),
                (121.4750, 31.4250, "上海海岸线")
            ],
            "深圳港": [
                (113.8500, 22.5000, "深圳海岸线"),
                (113.8550, 22.5050, "深圳海岸线"),
                (113.8600, 22.5100, "深圳海岸线"),
                (113.8650, 22.5150, "深圳海岸线"),
                (113.8700, 22.5200, "深圳海岸线")
            ],
            "天津港": [
                (117.7000, 38.9500, "天津海岸线"),
                (117.7050, 38.9550, "天津海岸线"),
                (117.7100, 38.9600, "天津海岸线"),
                (117.7150, 38.9650, "天津海岸线"),
                (117.7200, 38.9700, "天津海岸线")
            ],
            "大连港": [
                (121.6500, 38.9000, "大连海岸线"),
                (121.6550, 38.9050, "大连海岸线"),
                (121.6600, 38.9100, "大连海岸线"),
                (121.6650, 38.9150, "大连海岸线"),
                (121.6700, 38.9200, "大连海岸线")
            ],
            "宁波舟山港": [
                (121.9500, 29.9500, "宁波舟山海岸线"),
                (121.9550, 29.9550, "宁波舟山海岸线"),
                (121.9600, 29.9600, "宁波舟山海岸线"),
                (121.9650, 29.9650, "宁波舟山海岸线"),
                (121.9700, 29.9700, "宁波舟山海岸线")
            ]
        }

        # 主要港口的中心坐标，用于自动选择最近的海岸线
        self.port_centers = {
            "青岛港": (120.3200, 36.0650),
            "上海港": (121.4650, 31.4150),
            "深圳港": (113.8600, 22.5100),
            "天津港": (117.7100, 38.9600),
            "大连港": (121.6600, 38.9100),
            "宁波舟山港": (121.9600, 29.9600)
        }

    def get_nearest_coastline(self, lon: float, lat: float) -> List[Tuple[float, float, str]]:
        """
        根据经纬度获取最近港口的海岸线数据
        """
        # 计算到各个港口的距离
        min_distance = float('inf')
        nearest_port = "青岛港"  # 默认使用青岛港

        for port, center in self.port_centers.items():
            distance = math.sqrt((lon - center[0]) ** 2 + (lat - center[1]) ** 2)
            if distance < min_distance:
                min_distance = distance
                nearest_port = port

        print(f"选择最近港口: {nearest_port}, 距离: {min_distance:.4f}度")
        return self.coastline_data.get(nearest_port, self.coastline_data["青岛港"])

    def get_coastline_data_builtin(self, center_lon: float, center_lat: float) -> List[Tuple[float, float, str]]:
        """
        获取内置海岸线数据
        """
        coastline_data = self.get_nearest_coastline(center_lon, center_lat)
        print(f"使用内置海岸线数据: {len(coastline_data)}个点")
        return coastline_data

    def get_coastline_data_osm(self, center_lon: float, center_lat: float, radius_km: float = 10) -> List[
        Tuple[float, float, str]]:
        """
        从OpenStreetMap获取海岸线数据
        radius_km: 搜索半径（公里）
        """
        try:
            # 计算边界框
            lat_degree = radius_km / 111.0
            lon_degree = radius_km / (111.0 * math.cos(math.radians(center_lat)))

            bbox = (
                center_lon - lon_degree,  # min_lon
                center_lat - lat_degree,  # min_lat
                center_lon + lon_degree,  # max_lon
                center_lat + lat_degree  # max_lat
            )

            print(f"OpenStreetMap搜索范围: {bbox}")

            # 使用Overpass API查询海岸线数据
            overpass_url = "http://overpass-api.de/api/interpreter"

            # Overpass QL查询语句
            query = f"""
            [out:json][timeout:25];
            (
              way["natural"="coastline"]({bbox[1]},{bbox[0]},{bbox[3]},{bbox[2]});
            );
            out body;
            >;
            out skel qt;
            """

            response = requests.post(overpass_url, data={'data': query}, timeout=30)
            response.raise_for_status()

            data = response.json()
            coastline_points = []

            # 解析OpenStreetMap数据
            for element in data.get('elements', []):
                if element['type'] == 'way' and 'nodes' in element:
                    # 获取way的所有节点坐标
                    node_coords = {}
                    for node_id in element['nodes']:
                        for node in data['elements']:
                            if node['type'] == 'node' and node['id'] == node_id:
                                node_coords[node_id] = (node['lon'], node['lat'])

                    # 按节点顺序构建海岸线
                    for node_id in element['nodes']:
                        if node_id in node_coords:
                            coastline_points.append((
                                float(node_coords[node_id][0]),
                                float(node_coords[node_id][1]),
                                "OpenStreetMap海岸线"
                            ))

            print(f"从OpenStreetMap获取到 {len(coastline_points)} 个海岸线点")
            return coastline_points

        except Exception as e:
            print(f"从OpenStreetMap获取海岸线数据失败: {e}")
            return []


def point_on_line(point, line_start, line_end, tolerance=0.001):
    """
    判断点是否在线段上
    """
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
    """
    判断泊位是否在海岸线上
    """
    berth_name, berth_x, berth_y = berth_data

    for i in range(len(coastline_data) - 1):
        line_start = (coastline_data[i][0], coastline_data[i][1])
        line_end = (coastline_data[i + 1][0], coastline_data[i + 1][1])

        if point_on_line((berth_x, berth_y), line_start, line_end, tolerance):
            return True, coastline_data[i][2]

    return False, None


def main():
    """
    主程序
    """
    print("泊位海岸线位置判断程序（双数据源）")
    print("=" * 50)

    # 使用你的API密钥
    API_KEY = "568038d6988b466d946b65de33780b75"
    ship_client = ShipXYAPIClient(API_KEY)
    coastline_provider = CoastlineDataProvider()

    # 获取泊位信息
    print("\n请选择泊位数据获取方式:")
    print("1. 使用MMSI查询船舶位置")
    print("2. 手动输入经纬度")

    choice = input("请选择(1/2): ").strip()

    if choice == "1":
        # 使用MMSI查询
        mmsi = input("请输入船舶MMSI(9位数字): ").strip()
        berth_data = ship_client.get_ship_position(mmsi)

        if not berth_data:
            print("无法通过API获取船舶信息，请检查MMSI是否正确或使用手动输入")
            # 提供手动输入作为备选方案
            print("\n转为手动输入模式:")
            try:
                berth_name = input("请输入泊位名称: ").strip()
                lon = float(input("请输入经度: "))
                lat = float(input("请输入纬度: "))
                berth_data = (berth_name, lon, lat)
            except ValueError:
                print("坐标格式错误，程序退出")
                return
    else:
        # 手动输入
        try:
            berth_name = input("请输入泊位名称: ").strip()
            lon = float(input("请输入经度: "))
            lat = float(input("请输入纬度: "))
            berth_data = (berth_name, lon, lat)
        except ValueError:
            print("坐标格式错误，程序退出")
            return

    print(f"泊位信息: {berth_data[0]} ({berth_data[1]}, {berth_data[2]})")

    # 获取海岸线数据 - 双数据源
    print("\n获取海岸线数据...")

    # 使用内置海岸线数据
    coastline_data_builtin = coastline_provider.get_coastline_data_builtin(berth_data[1], berth_data[2])

    # 使用OpenStreetMap海岸线数据
    coastline_data_osm = coastline_provider.get_coastline_data_osm(berth_data[1], berth_data[2])

    # 判断位置关系 - 双数据源
    tolerance = 0.001  # 容差，可根据实际情况调整

    # 使用内置数据判断
    is_on_coastline_builtin, coastline_name_builtin = is_berth_on_coastline(berth_data, coastline_data_builtin,
                                                                            tolerance)

    # 使用OpenStreetMap数据判断
    is_on_coastline_osm, coastline_name_osm = is_berth_on_coastline(berth_data, coastline_data_osm, tolerance)

    # 综合判断结果
    print("\n" + "=" * 50)
    print("双数据源判断结果:")
    print(f"内置数据: {'在海岸线上' if is_on_coastline_builtin else '不在海岸线上'}")
    print(f"OpenStreetMap数据: {'在海岸线上' if is_on_coastline_osm else '不在海岸线上'}")
    print("=" * 50)

    # 最终判断逻辑：任一数据源判断为在海岸线上，即认为在海岸线上
    if is_on_coastline_builtin or is_on_coastline_osm:
        # 优先使用内置数据的海岸线名称，如果没有则使用OpenStreetMap的
        coastline_name = coastline_name_builtin if is_on_coastline_builtin else coastline_name_osm
        print(f"{berth_data[0]}在{coastline_name}上")
    else:
        print(f"{berth_data[0]}不在海岸线上")


if __name__ == "__main__":
    main()