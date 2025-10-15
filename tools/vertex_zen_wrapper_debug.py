#!/usr/bin/env python
"""
Vertex AI to Gemini API Bridge - Enhanced Version
Makes Vertex AI work with ZEN MCP Server
"""

import os
import sys
import logging

# 로깅 설정
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(r'D:\구매대행분석\tools\vertex_zen_debug.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

try:
    # 환경변수 설정
    os.environ['GEMINI_API_KEY'] = 'vertex-ai-service-account'
    os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = r"D:\구매대행분석\tools\제미나이 키\gen-lang-client-0595657543-1095fea9775b.json"
    os.environ['GOOGLE_CLOUD_PROJECT'] = 'gen-lang-client-0595657543'
    os.environ['GOOGLE_GENAI_USE_VERTEXAI'] = 'true'
    os.environ['VERTEX_AI_LOCATION'] = 'us-central1'
    
    logger.info("Environment variables set successfully")
    logger.debug(f"GEMINI_API_KEY: {os.environ.get('GEMINI_API_KEY')}")
    logger.debug(f"GOOGLE_CLOUD_PROJECT: {os.environ.get('GOOGLE_CLOUD_PROJECT')}")
    logger.debug(f"GOOGLE_GENAI_USE_VERTEXAI: {os.environ.get('GOOGLE_GENAI_USE_VERTEXAI')}")
    
    # ZEN 서버 경로 추가
    sys.path.insert(0, r"D:\구매대행분석\tools\zen-mcp-server")
    logger.info("ZEN server path added to sys.path")
    
    # ZEN 서버 실행
    import server
    logger.info("Starting ZEN MCP Server with Vertex AI backend")
    server.run()
    
except Exception as e:
    logger.error(f"Error starting server: {e}", exc_info=True)
    raise
