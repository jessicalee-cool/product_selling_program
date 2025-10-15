"""
ZEN MCP Server Patch for Vertex AI Support
이 패치는 ZEN 서버가 Vertex AI를 지원하도록 수정합니다
"""

import os
import sys

def patch_zen_for_vertex():
    """ZEN 서버에 Vertex AI 지원 추가"""
    
    # 1. providers 디렉토리에 vertex_provider.py 생성
    vertex_provider_code = '''
"""Vertex AI Provider for ZEN MCP"""

import os
from typing import Dict, Any, Optional, List
from google.cloud import aiplatform
from vertexai.generative_models import GenerativeModel
import vertexai

class VertexAIProvider:
    """Provider for Google Vertex AI (Enterprise Gemini)"""
    
    def __init__(self):
        # Vertex AI 초기화
        project = os.environ.get('GOOGLE_CLOUD_PROJECT', 'gen-lang-client-0595657543')
        location = os.environ.get('VERTEX_AI_LOCATION', 'us-central1')
        vertexai.init(project=project, location=location)
        
        self.models = {
            'gemini-2.5-flash': 'gemini-2.5-flash',
            'gemini-2.5-pro': 'gemini-2.5-pro',
            'gemini-2.0-flash': 'gemini-2.0-flash',
        }
    
    def is_model_supported(self, model_name: str) -> bool:
        """Check if model is supported"""
        return model_name in self.models or model_name in ['flash', 'pro']
    
    def get_available_models(self) -> List[str]:
        """Get list of available models"""
        return list(self.models.keys())
    
    async def generate_response(
        self,
        prompt: str,
        model: str = 'gemini-2.5-flash',
        **kwargs
    ) -> Dict[str, Any]:
        """Generate response using Vertex AI"""
        
        # 모델 이름 매핑
        if model == 'flash':
            model = 'gemini-2.5-flash'
        elif model == 'pro':
            model = 'gemini-2.5-pro'
        
        if model not in self.models:
            model = 'gemini-2.5-flash'
        
        try:
            gemini_model = GenerativeModel(self.models[model])
            response = gemini_model.generate_content(prompt)
            
            return {
                'content': response.text,
                'model': model,
                'provider': 'vertex-ai'
            }
        except Exception as e:
            raise Exception(f"Vertex AI error: {e}")
'''
    
    # 2. 파일 저장
    provider_path = r"D:\구매대행분석\tools\zen-mcp-server\providers\vertex_provider.py"
    with open(provider_path, 'w', encoding='utf-8') as f:
        f.write(vertex_provider_code)
    
    print(f"✅ Vertex AI Provider 생성: {provider_path}")
    
    # 3. server.py 수정 지침
    print("\n📝 server.py 수정 필요:")
    print("1. import 추가: from providers.vertex_provider import VertexAIProvider")
    print("2. configure_providers()에 추가:")
    print("""
    # Vertex AI 체크
    if os.environ.get('GOOGLE_APPLICATION_CREDENTIALS'):
        valid_providers.append("Vertex AI")
        has_vertex = True
    
    # Provider 등록
    if has_vertex:
        ModelProviderRegistry.register_provider(ProviderType.GOOGLE, VertexAIProvider)
    """)
    
    return True

if __name__ == "__main__":
    patch_zen_for_vertex()
