"""API路由定义"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.core.mission_optimizer import optimize_waypoints

router = APIRouter()

class PolygonPoint(BaseModel):
    """多边形顶点"""
    longitude: float
    latitude: float

class WaypointOptimizeRequest(BaseModel):
    """航点优化请求"""
    polygon_coords: List[PolygonPoint]
    flight_height_m: float
    gsd_cm: Optional[float] = None
    overlap_front: float = 0.6
    overlap_side: float = 0.4
    gimbal_pitch: float = -90
    main_angle: float = 0
    camera_mode: str = 'wide'
    use_set_cover: bool = True
    use_tsp: bool = True

@router.post("/wayline/optimize")
async def optimize_wayline(request: WaypointOptimizeRequest):
    """
    优化航点生成
    
    接收多边形坐标和参数，返回优化后的航点列表
    """
    try:
        # 转换坐标格式
        polygon_coords = [
            {'lng': p.longitude, 'lat': p.latitude}
            for p in request.polygon_coords
        ]
        
        # 验证输入
        if len(polygon_coords) < 3:
            raise HTTPException(
                status_code=400,
                detail="多边形至少需要3个顶点"
            )
        
        # 调用优化器
        result = optimize_waypoints(
            polygon_coords=polygon_coords,
            flight_height_m=request.flight_height_m,
            gsd_cm=request.gsd_cm,
            overlap_front=request.overlap_front,
            overlap_side=request.overlap_side,
            gimbal_pitch=request.gimbal_pitch,
            main_angle=request.main_angle,
            camera_mode=request.camera_mode,
            use_set_cover=request.use_set_cover,
            use_tsp=request.use_tsp
        )
        
        return {
            'code': 0,
            'message': 'success',
            'data': result
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"内部错误: {str(e)}")