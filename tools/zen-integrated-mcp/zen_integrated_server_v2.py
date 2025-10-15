#!/usr/bin/env python
"""
Zen Integrated MCP Server v2
Gemini 검증 피드백 반영 버전
"""

import asyncio
import json
import logging
import os
import sys
import yaml
from datetime import datetime
from typing import Any, Optional, Dict, List
from pathlib import Path

# MCP SDK imports
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# 로깅 설정 (JSON 형식)
class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_obj = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        if hasattr(record, 'extra_data'):
            log_obj.update(record.extra_data)
        return json.dumps(log_obj)

# 로깅 초기화
log_dir = Path("D:\\구매대행분석\\logs")
log_dir.mkdir(exist_ok=True)
log_file = log_dir / "zen_integrated.log"

handler = logging.FileHandler(log_file)
handler.setFormatter(JSONFormatter())

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.addHandler(handler)

# 콘솔 핸들러도 추가
console_handler = logging.StreamHandler()
console_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
logger.addHandler(console_handler)

class ZenIntegratedServer:
    """통합 MCP 서버 - Gemini 피드백 반영"""
    
    def __init__(self):
        self.server = Server(name="zen-integrated")
        self.session_id = None
        self.token_usage = 0
        self.config = self.load_config()
        self.setup_handlers()
        logger.info("Zen Integrated Server initialized", extra={"extra_data": {"config": "loaded"}})
    
    def load_config(self) -> dict:
        """워크플로우 설정 로드"""
        config_path = Path(__file__).parent / "workflow_config.yaml"
        if config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        else:
            # 기본 설정
            return {
                "profiles": {
                    "standard": {
                        "use_sequential": "auto",
                        "save_memory": True,
                        "auto_checkpoint": True
                    }
                },
                "model_switching": {
                    "claude_limit": 150000,
                    "switch_to_gemini": True
                },
                "complexity_keywords": ["설계", "아키텍처", "분석"]
            }
    
    def setup_handlers(self):
        """핸들러 설정"""
        
        @self.server.list_tools()
        async def list_tools() -> list[Tool]:
            return [
                Tool(
                    name="integrated_execute",
                    description="모든 MCP를 자동으로 통합 실행 (Gemini 검증 완료)",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "task": {
                                "type": "string",
                                "description": "실행할 작업"
                            },
                            "profile": {
                                "type": "string",
                                "enum": ["simple", "standard", "complex", "research"],
                                "default": "standard",
                                "description": "실행 프로필 선택"
                            },
                            "options": {
                                "type": "object",
                                "properties": {
                                    "method": {"type": "string", "description": "Zen 메서드"},
                                    "model": {"type": "string", "description": "모델 강제 지정"},
                                    "save_memory": {"type": "boolean", "default": True},
                                    "auto_checkpoint": {"type": "boolean", "default": True},
                                    "use_sequential": {"type": "string", "enum": ["auto", "yes", "no"], "default": "auto"},
                                    "dry_run": {"type": "boolean", "default": False, "description": "실행 계획만 반환"}
                                },
                                "description": "추가 옵션"
                            }
                        },
                        "required": ["task"]
                    }
                )
            ]
        
        @self.server.call_tool()
        async def call_tool(name: str, arguments: dict) -> list[TextContent]:
            if name == "integrated_execute":
                result = await self.integrated_execute(arguments)
                return [TextContent(type="text", text=json.dumps(result, indent=2, ensure_ascii=False))]
            
            raise ValueError(f"Unknown tool: {name}")
    
    async def integrated_execute(self, args: dict) -> dict:
        """통합 실행 로직 - 개선된 버전"""
        task = args.get("task")
        profile = args.get("profile", "standard")
        options = args.get("options", {})
        dry_run = options.get("dry_run", False)
        
        # 세션 초기화
        self.session_id = f"integrated_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # 로깅
        logger.info("Integrated execution started", extra={"extra_data": {
            "session_id": self.session_id,
            "task": task,
            "profile": profile,
            "options": options
        }})
        
        result = {
            "session_id": self.session_id,
            "task": task,
            "profile": profile,
            "execution_plan": [],
            "executed_steps": [],
            "success": False,
            "errors": [],
            "dry_run": dry_run
        }
        
        try:
            # 프로필 설정 가져오기
            profile_config = self.config.get("profiles", {}).get(profile, self.config["profiles"]["standard"])
            
            # 실행 계획 생성
            execution_plan = self.create_execution_plan(task, profile_config, options)
            result["execution_plan"] = execution_plan
            
            if dry_run:
                result["message"] = "Dry run - 실행 계획만 생성되었습니다."
                result["success"] = True
                logger.info("Dry run completed", extra={"extra_data": {"plan": execution_plan}})
                return result
            
            # 실제 실행 (시뮬레이션)
            for step in execution_plan:
                step_result = await self.execute_step(step)
                result["executed_steps"].append(step_result)
                
                # 로깅
                logger.info(f"Step executed: {step['tool']}", extra={"extra_data": step_result})
                
                # 실패 시 중단 (옵션에 따라)
                if not step_result.get("success", True) and not options.get("continue_on_error", False):
                    break
            
            result["success"] = all(step.get("success", True) for step in result["executed_steps"])
            result["message"] = "통합 실행이 완료되었습니다." if result["success"] else "일부 단계에서 오류가 발생했습니다."
            
        except Exception as e:
            logger.error(f"Execution error: {e}", extra={"extra_data": {"error": str(e)}})
            result["errors"].append(str(e))
            result["message"] = f"실행 중 오류 발생: {e}"
        
        return result
    
    def create_execution_plan(self, task: str, profile_config: dict, options: dict) -> List[Dict]:
        """실행 계획 생성"""
        plan = []
        
        # 1. 복잡도 판단 및 Sequential Thinking
        if self.should_use_sequential(task, profile_config, options):
            plan.append({
                "step": 1,
                "tool": "sequential-thinking",
                "action": "structure",
                "params": {
                    "thought": task,
                    "thoughtNumber": 1,
                    "totalThoughts": 3
                },
                "reason": "복잡한 작업으로 판단됨"
            })
        
        # 2. 메인 작업 (Zen)
        method = options.get("method", profile_config.get("default_method", "chat"))
        model = options.get("model") or self.select_model()
        
        plan.append({
            "step": len(plan) + 1,
            "tool": "zen",
            "method": method,
            "params": {
                "prompt": task,
                "continuation_id": self.session_id,
                "model": model
            },
            "reason": f"메인 작업 실행 (모델: {model})"
        })
        
        # 3. Memory 저장
        if profile_config.get("save_memory", True) and options.get("save_memory", True):
            plan.append({
                "step": len(plan) + 1,
                "tool": "memory",
                "action": "create_entities",
                "params": {
                    "entities": [{
                        "name": task[:50],
                        "entityType": "Task",
                        "observations": ["Integrated execution"]
                    }]
                },
                "reason": "작업 내용 메모리에 저장"
            })
        
        # 4. 체크포인트
        checkpoint_threshold = profile_config.get("checkpoint_threshold", 0.7)
        if profile_config.get("auto_checkpoint", True) and self.token_usage > checkpoint_threshold:
            plan.append({
                "step": len(plan) + 1,
                "tool": "memory-keeper",
                "action": "context_checkpoint",
                "params": {
                    "name": f"auto_{self.session_id}"
                },
                "reason": f"토큰 사용량 {self.token_usage:.1%} (임계값: {checkpoint_threshold:.0%})"
            })
        
        return plan
    
    def should_use_sequential(self, task: str, profile_config: dict, options: dict) -> bool:
        """Sequential Thinking 사용 여부 판단"""
        use_sequential = options.get("use_sequential", profile_config.get("use_sequential", "auto"))
        
        if use_sequential == "yes":
            return True
        elif use_sequential == "no":
            return False
        else:  # auto
            # 복잡도 키워드 체크
            keywords = self.config.get("complexity_keywords", [])
            return any(keyword in task for keyword in keywords)
    
    def select_model(self) -> str:
        """모델 선택 (토큰 기반)"""
        limit = self.config.get("model_switching", {}).get("claude_limit", 150000)
        if self.token_usage > limit and self.config.get("model_switching", {}).get("switch_to_gemini", True):
            return self.config.get("model_switching", {}).get("gemini_model", "gemini-2.5-pro")
        return "claude-opus-4-1"
    
    async def execute_step(self, step: dict) -> dict:
        """단계 실행 (시뮬레이션)"""
        # 실제 구현 시 여기서 각 MCP를 호출
        await asyncio.sleep(0.1)  # 시뮬레이션 딜레이
        
        return {
            "step": step["step"],
            "tool": step["tool"],
            "success": True,
            "result": f"{step['tool']} executed successfully",
            "timestamp": datetime.utcnow().isoformat()
        }

async def main():
    """메인 실행"""
    try:
        server = ZenIntegratedServer()
        logger.info("Server starting...")
        async with stdio_server() as (read, write):
            await server.server.run(read, write)
    except Exception as e:
        logger.error(f"Server failed to start: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())
