#!/usr/bin/env python3
"""
Context Bridge - Claude ↔ Gemini 맥락 전달 도구
"""
import json
import time
from datetime import datetime

class ContextBridge:
    def __init__(self):
        self.session_id = f"bridge_{int(time.time())}"
        
    def save_from_gemini(self, work_summary):
        """Gemini 작업 내용을 저장"""
        checkpoint_name = f"gemini_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # 1. 구조화된 데이터 저장
        save_data = {
            "timestamp": datetime.now().isoformat(),
            "source": "gemini",
            "session_id": self.session_id,
            "work_summary": work_summary,
            "instruction_for_claude": """
            이전 작업 내용입니다:
            1. 완료된 작업 확인
            2. 다음 단계 확인
            3. 코드 스니펫 확인
            4. 이어서 작업 진행
            """
        }
        
        # Memory Keeper에 저장
        print(f"""
        # Memory Keeper에 저장할 명령:
        
        context_save(
            key="bridge_context",
            value='''{json.dumps(save_data, indent=2)}'''
        )
        
        context_checkpoint(
            name="{checkpoint_name}",
            description="Gemini 작업 내용 백업"
        )
        
        memory:create_entities([{{
            "name": "Gemini_Context_{checkpoint_name}",
            "entityType": "Context",
            "observations": {json.dumps(work_summary['key_points'])}
        }}])
        """)
        
        return checkpoint_name
        
    def restore_to_claude(self, checkpoint_name=None):
        """Claude에서 맥락 복원"""
        
        if checkpoint_name:
            restore_cmd = f'context_restore_checkpoint(name="{checkpoint_name}")'
        else:
            restore_cmd = 'context_get(key="bridge_context")'
            
        print(f"""
        # Claude에서 실행할 복원 명령:
        
        # 1. Memory Keeper 복원
        {restore_cmd}
        
        # 2. Memory 검색
        memory:search_nodes(query="Gemini_Context")
        
        # 3. 최근 작업 확인
        context_search(query="work_summary")
        
        # 복원 후 확인 메시지:
        "이전 Gemini 작업 내용을 복원했습니다. 이어서 진행하겠습니다."
        """)
        
    def create_handoff_package(self, current_work):
        """전달 패키지 생성"""
        package = {
            "handoff_time": datetime.now().isoformat(),
            "current_state": {
                "task": current_work.get("task", ""),
                "progress": current_work.get("progress", 0),
                "completed_steps": current_work.get("completed", []),
                "pending_steps": current_work.get("pending", []),
                "blockers": current_work.get("blockers", []),
                "notes": current_work.get("notes", "")
            },
            "files_modified": current_work.get("files", []),
            "key_decisions": current_work.get("decisions", []),
            "code_context": current_work.get("code", {}),
            "next_actions": current_work.get("next_actions", [])
        }
        
        return package

# 사용 예시
if __name__ == "__main__":
    bridge = ContextBridge()
    
    # Gemini에서 작업 중...
    current_work = {
        "task": "네이버 API 통합",
        "progress": 70,
        "completed": [
            "API 클라이언트 구현",
            "기본 에러 처리"
        ],
        "pending": [
            "재시도 로직",
            "테스트 코드"
        ],
        "key_points": [
            "async/await 패턴 사용",
            "3회 재시도 구현"
        ]
    }
    
    # 저장
    checkpoint = bridge.save_from_gemini(current_work)
    print(f"\n✅ 체크포인트 생성: {checkpoint}")
    
    # Claude로 전환 시
    print("\n" + "="*50)
    print("Claude 새 세션에서 실행:")
    print("="*50)
    bridge.restore_to_claude(checkpoint)
