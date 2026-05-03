import math
import requests
import json
from typing import List, Tuple, Optional


class ShipXYDataFetcher:
    """
    船讯网数据获取类
    注意：需要船讯网的API密钥和相应的访问权限
    """

    def __init__(self, api_key: str, base_url: str = "https://api.shipxy.com/v3/console/myapp"):
        self.api_key = api_key
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

    def get_berth_info(self, berth_name: str) -> Optional[Tuple[str, float, float]]:
        """
        从船讯网获取泊位信息
        返回: (泊位名称, 经度, 纬度)
        """
        try:
            # 船讯网泊位查询API（示例URL，实际需要查看船讯网API文档）
            url = f"{self.base_url}/api/berth/search"
            params = {
                "name": berth_name,
                "apikey": self.api_key
            }

            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            response.raise_for_status()

            data = response.json()

            if data.get("success") and data.get("data"):
                berth_data = data["data"][0]  # 取第一个匹配结果
                return (
                    berth_data.get("name", berth_name),
                    float(berth_data["longitude"]),
                    float(berth_data["latitude"])
                )

        except Exception as e:
            print(f"获取泊位信息失败: {e}")

        return None

    def get_coastline_data(self, area: str, bbox: Optional[Tuple[float, float, float, float]] = None) -> List[
        Tuple[float, float, str]]:
        """
        从船讯网获取海岸线数据
        bbox: (min_lon, min_lat, max_lon, max_lat)
        返回: [(经度, 纬度, 海岸线名称), ...]
        """
        coastline_data = []

        try:
            # 船讯网海岸线数据API（示例URL）
            url = f"{self.base_url}/api/coastline"
            params = {
                "area": area,
                "apikey": self.api_key
            }

            if bbox:
                params["bbox"] = f"{bbox[0]},{bbox[1]},{bbox[2]},{bbox[3]}"

            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            response.raise_for_status()

            data = response.json()

            if data.get("success") and data.get("features"):
                for feature in data["features"]:
                    if feature["geometry"]["type"] == "LineString":
                        coordinates = feature["geometry"]["coordinates"]
                        coastline_name = feature["properties"].get("name", area)

                        for coord in coordinates:
                            coastline_data.append((
                                float(coord[0]),  # 经度
                                float(coord[1]),  # 纬度
                                coastline_name
                            ))

        except Exception as e:
            print(f"获取海岸线数据失败: {e}")

        return coastline_data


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
            return True, coastline_data[i][2]

    return False, None


def manual_input_mode():
    """
    手动输入模式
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


def shipxy_api_mode():
    """
    船讯网API模式
    """
    # 这里需要你配置船讯网的API密钥
    api_key = input("请输入船讯网API密钥: ").strip()
    if not api_key:
        print("未提供API密钥，使用示例密钥（实际使用时需要有效的API密钥）")
        api_key = "your_shipxy_api_key_here"  # 示例密钥

    fetcher = ShipXYDataFetcher(api_key)

    # 获取泊位信息
    berth_name = input("请输入要查询的泊位名称: ").strip()
    berth_data = fetcher.get_berth_info(berth_name)

    if not berth_data:
        print(f"未找到泊位 '{berth_name}' 的信息")
        return None, None

    print(f"找到泊位: {berth_data[0]} ({berth_data[1]}, {berth_data[2]})")

    # 获取海岸线数据
    area = input("请输入区域名称（如：青岛、上海）: ").strip()

    # 可以指定边界框来限制数据范围
    use_bbox = input("是否使用边界框限制范围？(y/n): ").strip().lower()
    bbox = None
    if use_bbox == 'y':
        try:
            min_lon = float(input("最小经度: "))
            min_lat = float(input("最小纬度: "))
            max_lon = float(input("最大经度: "))
            max_lat = float(input("最大纬度: "))
            bbox = (min_lon, min_lat, max_lon, max_lat)
        except ValueError:
            print("边界框格式错误，将获取整个区域的海岸线数据")

    coastline_data = fetcher.get_coastline_data(area, bbox)

    if not coastline_data:
        print(f"未找到区域 '{area}' 的海岸线数据")
        return None, None

    print(f"获取到 {len(coastline_data)} 个海岸线点")

    return berth_data, coastline_data


def main():
    """
    主函数
    """
    print("泊位海岸线位置判断程序 - 船讯网数据版")
    print("=" * 50)

    # 选择数据输入方式
    print("请选择数据输入方式：")
    print("1. 手动输入数据")
    print("2. 使用船讯网API获取真实数据")

    choice = input("请选择(1/2): ").strip()

    if choice == "2":
        # 使用船讯网API
        berth_data, coastline_data = shipxy_api_mode()
        if not berth_data or not coastline_data:
            print("数据获取失败，程序退出")
            return
    else:
        # 手动输入数据
        berth_data = manual_input_mode()
        if not berth_data:
            return

        # 手动输入海岸线数据
        print("请输入海岸线数据（每行一个点，格式：经度,纬度[,海岸线名称]，空行结束输入）：")
        coastline_data = []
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
                    coastline_data.append((x, y, coastline_name or "海岸线"))
            except ValueError:
                print("坐标格式错误，请重新输入该点：")

    if len(coastline_data) < 2:
        print("海岸线数据至少需要2个点")
        return

    # 设置容差（可根据实际情况调整）
    # 0.001度大约相当于100米，可根据精度需求调整
    tolerance = 0.001

    # 判断泊位是否在海岸线上
    is_on_coastline, found_coastline_name = is_berth_on_coastline(
        berth_data, coastline_data, tolerance
    )

    # 输出结果
    berth_name = berth_data[0]
    if is_on_coastline:
        coast_name = found_coastline_name or coastline_data[0][2] if coastline_data else "海岸线"
        print(f"{berth_name}在{coast_name}上")
    else:
        print(f"{berth_name}不在海岸线上")


if __name__ == "__main__":
    main()