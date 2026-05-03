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

    def build_request_url(self, endpoint: str, params: dict) -> str:
        """
        步骤1: 拼接HTTP请求URL
        将API密钥作为必填参数一同发送
        """
        # 添加API密钥到参数中
        params['key'] = self.api_key

        # 构建查询字符串
        query_string = '&'.join([f"{k}={v}" for k, v in params.items()])

        # 拼接完整URL
        full_url = f"{self.base_url}/{endpoint}?{query_string}"

        print(f"请求URL: {full_url}")  # 调试信息
        return full_url

    def send_request_and_receive_data(self, url: str) -> Optional[dict]:
        """
        步骤2: 发送请求并接收数据
        """
        try:
            print("发送API请求...")
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            # 船讯网API返回JSON格式数据
            data = response.json()
            print("成功接收JSON格式数据")
            return data

        except requests.exceptions.RequestException as e:
            print(f"请求失败: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"JSON解析失败: {e}")
            return None

    def parse_and_process_berth_data(self, data: dict) -> Optional[Tuple[str, float, float]]:
        """
        步骤3: 解析船舶位置数据
        返回: (船舶/泊位名称, 经度, 纬度)
        """
        if not data:
            return None

        try:
            # 根据船讯网API文档解析响应
            # 文档中示例响应格式需要根据实际调整

            # 检查API返回状态
            if data.get('status') != 0:
                print(f"API返回错误状态: {data.get('status')}, 消息: {data.get('message')}")
                return None

            # 解析船舶数据
            ship_data = data.get('data', {})

            if ship_data:
                # 提取船舶信息
                ship_name = ship_data.get('name', '未知船舶')
                lon = ship_data.get('lon', 0)  # 经度
                lat = ship_data.get('lat', 0)  # 纬度

                # 如果有中文名，优先使用
                chinese_name = ship_data.get('cname')
                if chinese_name:
                    ship_name = chinese_name

                print(f"解析到船舶: {ship_name}, 位置: ({lon}, {lat})")
                return (ship_name, float(lon), float(lat))
            else:
                print("未找到船舶数据")
                return None

        except Exception as e:
            print(f"数据解析处理失败: {e}")
            print(f"原始数据: {json.dumps(data, indent=2, ensure_ascii=False)}")
            return None

    def get_ship_position(self, mmsi: str) -> Optional[Tuple[str, float, float]]:
        """
        使用单船位置查询接口获取船舶位置
        MMSI: 船舶的唯一识别码（9位数字）
        """
        # 步骤1: 拼接URL
        endpoint = "GetSingleShip"
        params = {
            "mmsi": mmsi
        }
        url = self.build_request_url(endpoint, params)

        # 步骤2: 发送请求并接收数据
        data = self.send_request_and_receive_data(url)

        # 步骤3: 解析和处理数据
        return self.parse_and_process_berth_data(data)


class CoastlineDataProvider:
    """
    海岸线数据提供者
    由于船讯网没有直接的海岸线API，我们使用其他数据源
    """

    def get_coastline_from_openstreetmap(self, bbox: Tuple[float, float, float, float]) -> List[
        Tuple[float, float, str]]:
        """
        从OpenStreetMap获取海岸线数据
        bbox: (min_lon, min_lat, max_lon, max_lat)
        """
        try:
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
                                "海岸线"
                            ))

            print(f"从OpenStreetMap获取到 {len(coastline_points)} 个海岸线点")
            return coastline_points

        except Exception as e:
            print(f"从OpenStreetMap获取海岸线数据失败: {e}")
            return self.get_sample_coastline_data()

    def get_sample_coastline_data(self) -> List[Tuple[float, float, str]]:
        """获取示例海岸线数据（当其他数据源不可用时使用）"""
        print("使用示例海岸线数据")
        return [
            (120.3000, 36.0500, "海岸线"),
            (120.3100, 36.0600, "海岸线"),
            (120.3200, 36.0700, "海岸线"),
            (120.3300, 36.0750, "海岸线"),
            (120.3400, 36.0800, "海岸线"),
        ]

    def get_coastline_data(self, center_lon: float, center_lat: float, radius_km: float = 10) -> List[
        Tuple[float, float, str]]:
        """
        获取指定位置周围的海岸线数据
        radius_km: 搜索半径（公里）
        """
        # 计算边界框
        # 简化的计算：1度纬度约111公里，1度经度约111*cos(lat)公里
        lat_degree = radius_km / 111.0
        lon_degree = radius_km / (111.0 * math.cos(math.radians(center_lat)))

        bbox = (
            center_lon - lon_degree,  # min_lon
            center_lat - lat_degree,  # min_lat
            center_lon + lon_degree,  # max_lon
            center_lat + lat_degree  # max_lat
        )

        print(f"搜索范围: {bbox}")
        return self.get_coastline_from_openstreetmap(bbox)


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
    print("泊位海岸线位置判断程序 - 船讯网API集成版")
    print("=" * 50)

    # 使用你的API密钥
    API_KEY = "568038d6988b466d946b65de33780b75"
    ship_client = ShipXYAPIClient(API_KEY)
    coastline_provider = CoastlineDataProvider()

    # 获取泊位信息
    print("\n步骤1: 获取泊位信息")
    print("请选择输入方式:")
    print("1. 使用MMSI查询船舶位置")
    print("2. 手动输入经纬度")

    choice = input("请选择(1/2): ").strip()

    if choice == "1":
        # 使用MMSI查询
        mmsi = input("请输入船舶MMSI(9位数字): ").strip()
        berth_data = ship_client.get_ship_position(mmsi)

        if not berth_data:
            print("无法通过API获取船舶信息，请检查MMSI是否正确")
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

    print(f"✓ 泊位信息: {berth_data[0]} ({berth_data[1]}, {berth_data[2]})")

    # 获取海岸线数据
    print("\n步骤2: 获取海岸线数据")
    coastline_data = coastline_provider.get_coastline_data(berth_data[1], berth_data[2])
    print(f"✓ 获取到 {len(coastline_data)} 个海岸线点")

    # 判断位置关系
    print("\n步骤3: 判断位置关系")
    tolerance = 0.001  # 容差，可根据实际情况调整
    is_on_coastline, coastline_name = is_berth_on_coastline(berth_data, coastline_data, tolerance)

    # 输出结果
    if is_on_coastline:
        print(f"\n>>> 结果: {berth_data[0]}在{coastline_name}上")
    else:
        print(f"\n>>> 结果: {berth_data[0]}不在海岸线上")


if __name__ == "__main__":
    main()