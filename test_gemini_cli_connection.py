"""Gemini CLI 2.5 Pro 테스트"""
import sys
import asyncio
import logging

# Path 추가
sys.path.insert(0, r'D:\구매대행분석\tools\zen-mcp-server')

# 로깅 설정
logging.basicConfig(level=logging.INFO)

async def test_gemini_cli():
    """Gemini CLI 테스트"""
    try:
        from providers.gemini_hybrid import GeminiModelProvider
        
        print("=" * 60)
        print("Gemini CLI 2.5 Pro Connection Test")
        print("=" * 60)
        
        # Provider 초기화
        provider = GeminiModelProvider()
        print("✅ Hybrid Provider initialized\n")
        
        # CLI로 쿼리 실행
        print("🚀 Sending query to Gemini CLI...")
        response = await provider.query(
            prompt="Hello! Please tell me which model you are and confirm you're running via CLI, not API.",
            model_name="gemini-cli"  # CLI 사용
        )
        
        print("\n📝 Response from Gemini CLI:")
        print("-" * 40)
        print(response.content)
        print("-" * 40)
        
        # 모델 정보 출력
        if hasattr(response, 'model_info'):
            print(f"\n📊 Model Info: {response.model_info}")
        
        print("\n✅ Test completed successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_gemini_cli())
