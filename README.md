# Waypoint Optimization API

An AI-powered waypoint optimization service for drone missions using advanced algorithms including grid scanning, set cover optimization, and TSP path planning.

## Table of Contents

- [Features](#features)
- [Algorithm Overview](#algorithm-overview)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [API Documentation](#api-documentation)
- [TypeScript Integration](#typescript-integration)
- [Parameters](#parameters)
- [Project Structure](#project-structure)
- [Development](#development)

## Features

- 🎯 **Grid-based Candidate Generation**: Generates waypoint candidates using raster scanning algorithm
- 📐 **Set Cover Optimization**: Reduces waypoint count while maintaining coverage using greedy set cover algorithm
- 🗺️ **TSP Path Planning**: Optimizes waypoint sequence using Traveling Salesman Problem solver (OR-Tools)
- 📷 **Camera Model Support**: Supports multiple camera modes (wide, medium_tele, tele) with accurate GSD calculation
- ⚙️ **Configurable Parameters**: Adjustable overlap rates, flight height, gimbal pitch, and more
- 🌐 **RESTful API**: Clean FastAPI-based REST interface
- 📊 **Statistics**: Returns optimization statistics including reduction rate and coverage rate

## Algorithm Overview

The optimization process consists of three main stages:

### 1. Grid Candidate Generation
- Calculates camera footprint based on flight height and gimbal pitch
- Generates a grid of candidate waypoints using raster scanning
- Filters candidates to only include points within the polygon boundary
- Supports snake-pattern scanning for efficient coverage

### 2. Set Cover Optimization (Optional)
- Divides the polygon into cells
- Computes coverage matrix: which candidates cover which cells
- Uses greedy algorithm to select minimum waypoints that cover all cells
- Significantly reduces waypoint count while maintaining full coverage

### 3. TSP Path Optimization (Optional)
- Computes distance matrix between selected waypoints
- Solves Traveling Salesman Problem using OR-Tools (falls back to nearest neighbor)
- Orders waypoints to minimize total flight path distance

## Installation

### Prerequisites

- Python 3.8+
- pip

### Install Dependencies

```bash
cd route
pip install -r requirements.txt
```

### Required Packages

- `fastapi==0.104.1` - Web framework
- `uvicorn[standard]==0.24.0` - ASGI server
- `pydantic==2.5.0` - Data validation
- `numpy==1.24.3` - Numerical computing
- `shapely==2.0.1` - Geometric operations
- `scipy==1.11.3` - Scientific computing
- `ortools==9.8.3296` - Optimization algorithms
- `python-multipart==0.0.6` - Multipart form data

## Quick Start

### Start the Server

```bash
python run.py
```

The server will start on `http://localhost:11451` by default.

### Available Endpoints

- **API Documentation**: http://localhost:11451/docs
- **ReDoc**: http://localhost:11451/redoc
- **Health Check**: http://localhost:11451/health
- **Optimize Endpoint**: http://localhost:11451/api/v1/wayline/optimize

### Command Line Options

```bash
python run.py --port 11451          # Specify port
python run.py --host 0.0.0.0        # Specify host
python run.py --reload              # Development mode (auto-reload)
python run.py --workers 4           # Production mode (multiple workers)
```

## API Documentation

### POST `/api/v1/wayline/optimize`

Optimize waypoints for a polygon area.

#### Request Body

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

#### Response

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

## TypeScript Integration

### Installation

The TypeScript API client is located at `src/api/wayline-optimizer/index.ts`.

### Usage Example

```typescript
import { optimizeWaypoints, WaypointOptimizeRequest } from '/@/api/wayline-optimizer/index'

// Prepare request parameters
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

// Call the optimization API
try {
  const response = await optimizeWaypoints(params)
  
  if (response.code === 0) {
    console.log('Optimization successful!')
    console.log(`Generated ${response.data.waypoints.length} waypoints`)
    console.log(`Reduction rate: ${(response.data.stats.reduction_rate * 100).toFixed(1)}%`)
    
    // Use the optimized waypoints
    response.data.waypoints.forEach((wp, index) => {
      console.log(`Waypoint ${index + 1}:`, wp.lng, wp.lat, wp.height)
    })
  }
} catch (error) {
  console.error('Optimization failed:', error.message)
}
```

### TypeScript Interfaces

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

### Configuration

The default base URL is `http://localhost:11451`. To change it, modify the `OPTIMIZER_BASE_URL` constant in `src/api/wayline-optimizer/index.ts`:

```typescript
const OPTIMIZER_BASE_URL = 'http://your-server:11451'
```

## Parameters

### Required Parameters

- **polygon_coords**: Array of polygon vertices (minimum 3 points)
  - Each point: `{longitude: number, latitude: number}`
- **flight_height_m**: Flight altitude in meters

### Optional Parameters

- **gsd_cm**: Ground Sample Distance in cm/pixel (for validation)
- **overlap_front**: Forward overlap rate (0.0-1.0, default: 0.6)
- **overlap_side**: Side overlap rate (0.0-1.0, default: 0.4)
- **gimbal_pitch**: Gimbal pitch angle in degrees (-90 to -45, default: -90)
  - -90°: Nadir (straight down)
  - -45°: Oblique
- **main_angle**: Main flight direction angle in degrees (default: 0)
- **camera_mode**: Camera mode (`'wide'`, `'medium_tele'`, `'tele'`, default: `'wide'`)
- **use_set_cover**: Enable set cover optimization (default: true)
- **use_tsp**: Enable TSP path optimization (default: true)

### Camera Modes

- **wide**: Wide-angle lens (24mm focal length)
- **medium_tele**: Medium telephoto (70mm focal length)
- **tele**: Telephoto lens (168mm focal length)

## Project Structure

```
route/
├── app/
│   ├── api/
│   │   └── routes.py          # API route definitions
│   ├── core/
│   │   ├── camera_model.py    # Camera model and GSD calculation
│   │   ├── candidate_generator.py  # Grid candidate generation
│   │   ├── coverage_mapper.py      # Coverage cell mapping
│   │   ├── mission_optimizer.py    # Main optimization logic
│   │   ├── set_cover.py            # Set cover algorithm
│   │   └── tsp_solver.py           # TSP solver
│   ├── utils/
│   │   ├── coordinates.py     # Coordinate conversion utilities
│   │   └── geometry.py        # Geometric utilities
│   ├── config.py              # Configuration settings
│   └── main.py                # FastAPI application
├── run.py                     # Server entry point
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Development

### Running in Development Mode

```bash
python run.py --reload
```

This enables auto-reload on code changes.

### Running in Production

```bash
python run.py --workers 4 --port 11451
```

### Testing the API

Use the interactive API documentation at http://localhost:11451/docs to test endpoints.

### Environment Variables

Create a `.env` file in the `route` directory to override default settings:

```env
API_HOST=0.0.0.0
API_PORT=11451
CORS_ORIGINS=["*"]
```

## License

This project is part of the agricultural drone frontend system.

## Support

For issues and questions, please refer to the main project documentation.

