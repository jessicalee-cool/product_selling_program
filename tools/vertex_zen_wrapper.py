#!/usr/bin/env python
"""
Vertex AI를 ZEN MCP처럼 작동시키는 래퍼
Gemini 2.5 버전을 명시적으로 사용
"""
import os
import sys
import logging

# 디버깅용 로깅
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('D:/구매대행분석/logs/vertex_zen_debug.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Gemini 2.5 모델을 명시적으로 지정
os.environ['GEMINI_API_KEY'] = 'vertex-ai-service-account'
os.environ['GOOGLE_GENAI_USE_VERTEXAI'] = 'true'
os.environ['GEMINI_MODEL'] = 'gemini-2.5-flash'  # 2.5 버전 명시
os.environ['DEFAULT_MODEL'] = 'gemini-2.5-flash'  # 기본 모델도 2.5로

# Service Account 설정
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = r'D:\구매대행분석\utils\apis\gen-lang-client-0595657543-1095fea9775b.json'
os.environ['GOOGLE_CLOUD_PROJECT'] = 'gen-lang-client-0595657543'
os.environ['GOOGLE_CLOUD_REGION'] = 'global'  # global 리전 사용

logger.info("=== Vertex AI ZEN Wrapper Started ===")
logger.info(f"Model: {os.environ.get('GEMINI_MODEL')}")
logger.info(f"Project: {os.environ.get('GOOGLE_CLOUD_PROJECT')}")
logger.info(f"Region: {os.environ.get('GOOGLE_CLOUD_REGION')}")

# ZEN MCP 서버 실행
zen_path = r'C:\Users\agrip\AppData\Local\npm-cache\_npx\a331e91219bf0136\node_modules\mcp-server-zen'
sys.path.insert(0, zen_path)

try:
    # ZEN 서버 시작
    import subprocess
    result = subprocess.run([
        sys.executable,
        '-m', 'mcp_server_zen',
        '--model', 'gemini-2.5-flash'  # 명시적 모델 전달
    ], cwd=zen_path)
    sys.exit(result.returncode)
except Exception as e:
    logger.error(f"Failed to start ZEN server: {e}")
    sys.exit(1)
