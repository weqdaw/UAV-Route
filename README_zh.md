# 航点优化API服务

基于AI算法的无人机航点优化服务，使用网格扫描、集合覆盖优化和TSP路径规划等先进算法。

## 目录

- [功能特性](#功能特性)
- [算法概述](#算法概述)
- [安装说明](#安装说明)
- [快速开始](#快速开始)
- [API文档](#api文档)
- [TypeScript集成](#typescript集成)
- [参数说明](#参数说明)
- [项目结构](#项目结构)
- [开发指南](#开发指南)

## 功能特性

- 🎯 **基于网格的候选点生成**：使用栅格扫描算法生成航点候选点
- 📐 **集合覆盖优化**：使用贪心集合覆盖算法减少航点数量，同时保持覆盖完整性
- 🗺️ **TSP路径规划**：使用旅行商问题求解器（OR-Tools）优化航点顺序
- 📷 **相机模型支持**：支持多种相机模式（wide、medium_tele、tele），精确计算GSD
- ⚙️ **可配置参数**：可调节重叠率、飞行高度、云台俯仰角等参数
- 🌐 **RESTful API**：基于FastAPI的REST接口
- 📊 **统计信息**：返回优化统计信息，包括减少率和覆盖率

## 算法概述

优化过程包含三个主要阶段：

### 1. 网格候选点生成
- 根据飞行高度和云台俯仰角计算相机覆盖范围
- 使用栅格扫描算法生成候选航点网格
- 过滤候选点，仅保留多边形边界内的点
- 支持蛇形扫描模式，提高覆盖效率

### 2. 集合覆盖优化（可选）
- 将多边形划分为单元网格
- 计算覆盖矩阵：哪些候选点覆盖哪些单元
- 使用贪心算法选择最少的航点覆盖所有单元
- 在保持完整覆盖的同时显著减少航点数量

### 3. TSP路径优化（可选）
- 计算选定航点之间的距离矩阵
- 使用OR-Tools求解旅行商问题（失败时回退到最近邻算法）
- 对航点进行排序，最小化总飞行路径距离

## 安装说明

### 前置要求

- Python 3.8+
- pip

### 安装依赖

```bash
cd route
pip install -r requirements.txt
```

### 必需包

- `fastapi==0.104.1` - Web框架
- `uvicorn[standard]==0.24.0` - ASGI服务器
- `pydantic==2.5.0` - 数据验证
- `numpy==1.24.3` - 数值计算
- `shapely==2.0.1` - 几何运算
- `scipy==1.11.3` - 科学计算
- `ortools==9.8.3296` - 优化算法
- `python-multipart==0.0.6` - 多部分表单数据

## 快速开始

### 启动服务器

```bash
python run.py
```

服务器默认在 `http://localhost:11451` 启动。

### 可用端点

- **API文档**：http://localhost:11451/docs
- **ReDoc文档**：http://localhost:11451/redoc
- **健康检查**：http://localhost:11451/health
- **优化接口**：http://localhost:11451/api/v1/wayline/optimize

### 命令行选项

```bash
python run.py --port 11451          # 指定端口
python run.py --host 0.0.0.0        # 指定主机
python run.py --reload              # 开发模式（自动重载）
python run.py --workers 4            # 生产模式（多进程）
```

## API文档

### POST `/api/v1/wayline/optimize`

优化多边形区域的航点。

#### 请求体

```json
{
  "polygon_coords": [
    {"longitude": 116.3974, "latitude": 39.9093},
    {"longitude": 116.4074, "latitude": 39.9093},
    {"longitude": 116.4074, "latitude": 39.9193},
    {"longitude": 116.3974, "latitude": 39.9193}
  ],
  "flight_height_m": 100,
  "gsd_cm": 2.5,
  "overlap_front": 0.6,
  "overlap_side": 0.4,
  "gimbal_pitch": -90,
  "main_angle": 0,
  "camera_mode": "wide",
  "use_set_cover": true,
  "use_tsp": true
}
```

#### 响应

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "waypoints": [
      {
        "lng": 116.3974,
        "lat": 39.9093,
        "height": 100,
        "pitch": -90
      }
    ],
    "stats": {
      "total_candidates": 150,
      "selected_waypoints": 45,
      "reduction_rate": 0.7,
      "coverage_rate": 1.0
    }
  }
}
```

## TypeScript集成

### 安装

TypeScript API客户端位于 `src/api/wayline-optimizer/index.ts`。

### 使用示例

```typescript
import { optimizeWaypoints, WaypointOptimizeRequest } from '/@/api/wayline-optimizer/index'

// 准备请求参数
const params: WaypointOptimizeRequest = {
  polygon_coords: [
    { longitude: 116.3974, latitude: 39.9093 },
    { longitude: 116.4074, latitude: 39.9093 },
    { longitude: 116.4074, latitude: 39.9193 },
    { longitude: 116.3974, latitude: 39.9193 }
  ],
  flight_height_m: 100,
  gsd_cm: 2.5,
  overlap_front: 0.6,
  overlap_side: 0.4,
  gimbal_pitch: -90,
  main_angle: 0,
  camera_mode: 'wide',
  use_set_cover: true,
  use_tsp: true
}

// 调用优化API
try {
  const response = await optimizeWaypoints(params)
  
  if (response.code === 0) {
    console.log('优化成功！')
    console.log(`生成了 ${response.data.waypoints.length} 个航点`)
    console.log(`减少率: ${(response.data.stats.reduction_rate * 100).toFixed(1)}%`)
    
    // 使用优化后的航点
    response.data.waypoints.forEach((wp, index) => {
      console.log(`航点 ${index + 1}:`, wp.lng, wp.lat, wp.height)
    })
  }
} catch (error) {
  console.error('优化失败:', error.message)
}
```

### TypeScript接口定义

```typescript
interface PolygonPoint {
  longitude: number
  latitude: number
}

interface WaypointOptimizeRequest {
  polygon_coords: PolygonPoint[]
  flight_height_m: number
  gsd_cm?: number
  overlap_front?: number
  overlap_side?: number
  gimbal_pitch?: number
  main_angle?: number
  camera_mode?: string
  use_set_cover?: boolean
  use_tsp?: boolean
}

interface OptimizedWaypoint {
  lng: number
  lat: number
  height: number
  pitch?: number
}

interface OptimizationStats {
  total_candidates: number
  selected_waypoints: number
  reduction_rate: number
  coverage_rate: number
}

interface WaypointOptimizeResponse {
  code: number
  message: string
  data: {
    waypoints: OptimizedWaypoint[]
    stats: OptimizationStats
  }
}
```

### 配置

默认的基础URL是 `http://localhost:11451`。要修改它，请编辑 `src/api/wayline-optimizer/index.ts` 中的 `OPTIMIZER_BASE_URL` 常量：

```typescript
const OPTIMIZER_BASE_URL = 'http://your-server:11451'
```

## 参数说明

### 必需参数

- **polygon_coords**: 多边形顶点数组（至少3个点）
  - 每个点格式：`{longitude: number, latitude: number}`
- **flight_height_m**: 飞行高度（米）

### 可选参数

- **gsd_cm**: 地面采样距离（厘米/像素，用于验证）
- **overlap_front**: 前向重叠率（0.0-1.0，默认：0.6）
- **overlap_side**: 侧向重叠率（0.0-1.0，默认：0.4）
- **gimbal_pitch**: 云台俯仰角（度，-90到-45，默认：-90）
  - -90°：正射（垂直向下）
  - -45°：倾斜
- **main_angle**: 主飞行方向角度（度，默认：0）
- **camera_mode**: 相机模式（`'wide'`、`'medium_tele'`、`'tele'`，默认：`'wide'`）
- **use_set_cover**: 启用集合覆盖优化（默认：true）
- **use_tsp**: 启用TSP路径优化（默认：true）

### 相机模式

- **wide**: 广角镜头（24mm焦距）
- **medium_tele**: 中长焦镜头（70mm焦距）
- **tele**: 长焦镜头（168mm焦距）

## 项目结构

```
route/
├── app/
│   ├── api/
│   │   └── routes.py          # API路由定义
│   ├── core/
│   │   ├── camera_model.py    # 相机模型和GSD计算
│   │   ├── candidate_generator.py  # 网格候选点生成
│   │   ├── coverage_mapper.py      # 覆盖单元映射
│   │   ├── mission_optimizer.py    # 主优化逻辑
│   │   ├── set_cover.py            # 集合覆盖算法
│   │   └── tsp_solver.py           # TSP求解器
│   ├── utils/
│   │   ├── coordinates.py     # 坐标转换工具
│   │   └── geometry.py         # 几何工具
│   ├── config.py              # 配置设置
│   └── main.py                # FastAPI应用
├── run.py                     # 服务器入口点
├── requirements.txt           # Python依赖
└── README_zh.md               # 本文档
```

## 开发指南

### 开发模式运行

```bash
python run.py --reload
```

这将启用代码变更时的自动重载。

### 生产模式运行

```bash
python run.py --workers 4 --port 11451
```

### 测试API

使用交互式API文档 http://localhost:11451/docs 来测试端点。

### 环境变量

在 `route` 目录下创建 `.env` 文件以覆盖默认设置：

```env
API_HOST=0.0.0.0
API_PORT=11451
CORS_ORIGINS=["*"]
```

## 许可证

本项目是农业无人机前端系统的一部分。

## 支持

如有问题和疑问，请参考主项目文档。

