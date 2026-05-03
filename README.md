# 电子海图与地理信息系统

<div align="center">

**泊位海岸线位置判断系统** — 基于船讯网API和地理信息系统

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-Academic-green.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/beahanbarry291994-cmd/electronic-chart-gis.svg)](https://github.com/beahanbarry291994-cmd/electronic-chart-gis/stargazers)

<img src="docs/images/berth_coastline_detection.png" width="80%" alt="Berth Coastline Detection"/>
<p><em>泊位海岸线位置判断可视化结果</em></p>

</div>

---

## Features

- **船讯网API集成** — 获取实时船舶位置数据
- **海岸线数据管理** — 内置数据 + OpenStreetMap 双数据源
- **泊位位置判断算法** — 点在线段上的几何计算
- **双数据源验证机制** — 交叉验证提高准确性
- **可视化演示** — 生成算法流程图和检测结果图

## Demo

### 泊位海岸线检测

<div align="center">
<img src="docs/images/dual_source_comparison.png" width="80%" alt="Dual Source Comparison"/>
<p><em>双数据源验证机制示意图</em></p>
</div>

### 算法流程

<div align="center">
<img src="docs/images/algorithm_flowchart.png" width="60%" alt="Algorithm Flowchart"/>
<p><em>泊位海岸线位置判断算法流程图</em></p>
</div>

### 容差检测

<div align="center">
<img src="docs/images/tolerance_demo.png" width="90%" alt="Tolerance Demo"/>
<p><em>不同容差下的检测结果对比</em></p>
</div>

## Project Structure

```
电子海图与地理信息系统/
├── main.py                  # 基础版本 - 泊位海岸线位置判断
├── test1.py                 # 船讯网API集成版
├── test2.py                 # 船讯网数据版
├── test3.py                 # API客户端版（单船位置查询）
├── test4.py                 # 双数据源版本（内置 + OpenStreetMap）
├── test5.py                 # 简化版（内置海岸线数据）
├── demo_visualization.py    # 演示可视化脚本
│
├── docs/                    # 文档和图片
│   └── images/              # 可视化结果图片
│
└── 论文文献/                 # 参考文献
```

## Quick Start

### Prerequisites

```bash
pip install requests matplotlib numpy
```

### Run

```bash
# 基础版本
python main.py

# 船讯网API版本
python test1.py

# 双数据源版本
python test4.py

# 简化版本
python test5.py

# 生成可视化图片
python demo_visualization.py
```

### 使用说明

1. **手动输入模式**:
   - 输入泊位名称和经纬度坐标
   - 输入海岸线数据点
   - 程序自动判断位置关系

2. **API查询模式**:
   - 输入船舶 MMSI 号
   - 程序通过船讯网API获取位置
   - 自动获取海岸线数据进行判断

## Algorithm Overview

### 点在线段判断

```python
def point_on_line(point, line_start, line_end, tolerance=0.001):
    # 1. 计算点到线段的投影
    # 2. 判断投影点是否在线段上
    # 3. 计算实际距离与容差比较
```

### 海岸线遍历

```python
def is_berth_on_coastline(berth_data, coastline_data, tolerance):
    # 遍历海岸线所有线段
    # 逐一判断泊位是否在当前线段上
```

### 双数据源验证

```python
# 1. 使用内置海岸线数据进行判断
is_on_coastline_builtin = is_berth_on_coastline(berth_data, coastline_builtin, tolerance)

# 2. 使用OpenStreetMap数据进行判断
is_on_coastline_osm = is_berth_on_coastline(berth_data, coastline_osm, tolerance)

# 3. 综合判断结果
if is_on_coastline_builtin or is_on_coastline_osm:
    print("在海岸线上")
```

## Configuration

### API 密钥

使用船讯网API需要配置密钥：
```python
API_KEY = "your_shipxy_api_key_here"
```

### 容差设置

```python
tolerance = 0.001  # 约100米精度
```

## Data Format

### 泊位数据

```
泊位名称,经度,纬度
青岛港1号泊位,120.3158,36.0671
```

### 海岸线数据

```
海岸线名称,经度1,纬度1;经度2,纬度2;...
青岛海岸线,120.3000,36.0500;120.3100,36.0600;120.3200,36.0700
```

## API Reference

### ShipXYAPIClient

```python
client = ShipXYAPIClient(api_key)
ship_data = client.get_ship_position(mmsi)
# 返回: (船舶名称, 经度, 纬度)
```

### CoastlineDataProvider

```python
provider = CoastlineDataProvider()
coastline = provider.get_nearest_coastline(lon, lat)
# 返回: 最近港口的海岸线数据
```

## License

本项目仅供学术研究使用
