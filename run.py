#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
航点优化服务入口文件
直接运行: python run.py
"""

import sys
import os
import argparse
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="drone-waypoint-optimizer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python run.py                    # 使用默认配置启动
  python run.py --port 8000        # 指定端口
  python run.py --host 127.0.0.1   # 指定主机
  python run.py --reload           # 开发模式（自动重载）
  python run.py --port 8000 --host 0.0.0.0  # 组合参数
        """
    )
    
    parser.add_argument(
        '--host',
        type=str,
        default='0.0.0.0',
        help='listen host (default: 0.0.0.0)'
    )
    
    parser.add_argument(
        '--port',
        type=int,
        default=11451,
        help='listen port (default: 11451)'
    )
    
    parser.add_argument(
        '--reload',
        action='store_true',
        help='development mode: auto reload on code change'
    )
    
    parser.add_argument(
        '--workers',
        type=int,
        default=1,
        help='number of workers (default: 1, recommended to use multiple in production environment)'
    )
    
    parser.add_argument(
        '--log-level',
        type=str,
        default='info',
        choices=['critical', 'error', 'warning', 'info', 'debug', 'trace'],
        help='log level (default: info)'
    )
    
    args = parser.parse_args()
    
    # 导入配置（如果存在）
    try:
        from app.config import settings
        # 使用配置文件中的值（如果命令行未指定）
        if args.host == '0.0.0.0' and hasattr(settings, 'api_host'):
            args.host = settings.api_host
        if args.port == 11451 and hasattr(settings, 'api_port'):
            args.port = settings.api_port
    except ImportError:
        pass
    
    # 导入应用
    try:
        from app.main import app
    except ImportError as e:
        print(f"import app failed: {e}")
        print("please ensure you are in the route directory and all dependencies are installed")
        sys.exit(1)
    
    # 导入uvicorn
    try:
        import uvicorn
    except ImportError:
        print("uvicorn not installed, please run: pip install uvicorn[standard]")
        sys.exit(1)
    
    # 打印启动信息
    print("=" * 60)
    print("drone-waypoint-optimizer")
    print("=" * 60)
    print(f"start: http://{args.host}:{args.port}")
    print(f"API: http://{args.host}:{args.port}/docs")
    print(f"Redoc: http://{args.host}:{args.port}/redoc")
    print(f"Health: http://{args.host}:{args.port}/health")
    print(f"reload: {'on' if args.reload else 'off'}")
    print(f"workers: {args.workers}")
    print("=" * 60)
    print("press Ctrl+C to stop")
    print("=" * 60)
    
    # start service
    uvicorn.run(
        "app.main:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        workers=args.workers if not args.reload else 1,  # reload模式不支持多进程
        log_level=args.log_level,
        access_log=True
    )

if __name__ == "__main__":
    main()