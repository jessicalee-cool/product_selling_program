#!/usr/bin/env python
"""
Zen Integrated MCP Server - Simple Version
MCP SDK 없이 작동하는 기본 버전
"""

import sys
import json
import asyncio
from typing import Any

async def handle_request(request: dict) -> dict:
    """요청 처리"""
    method = request.get("method", "")
    
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": request.get("id"),
            "result": {
                "protocolVersion": "0.1.0",
                "serverName": "zen-integrated",
                "capabilities": {
                    "tools": {
                        "listTools": True,
                        "callTool": True
                    }
                }
            }
        }
    
    elif method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": request.get("id"),
            "result": {
                "tools": [{
                    "name": "integrated_execute",
                    "description": "Execute integrated MCP workflow",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "task": {"type": "string"},
                            "profile": {"type": "string", "default": "standard"}
                        },
                        "required": ["task"]
                    }
                }]
            }
        }
    
    elif method == "tools/call":
        params = request.get("params", {})
        tool_name = params.get("name", "")
        
        if tool_name == "integrated_execute":
            arguments = params.get("arguments", {})
            task = arguments.get("task", "")
            profile = arguments.get("profile", "standard")
            
            # 실행 계획 생성
            plan = create_execution_plan(task, profile)
            
            return {
                "jsonrpc": "2.0",
                "id": request.get("id"),
                "result": {
                    "content": [{
                        "type": "text",
                        "text": json.dumps({
                            "task": task,
                            "profile": profile,
                            "execution_plan": plan,
                            "message": "Execution plan ready"
                        }, indent=2)
                    }]
                }
            }
    
    # 기본 응답
    return {
        "jsonrpc": "2.0",
        "id": request.get("id"),
        "error": {
            "code": -32601,
            "message": f"Method not found: {method}"
        }
    }

def create_execution_plan(task: str, profile: str) -> list:
    """실행 계획 생성"""
    plan = []
    
    # 복잡한 작업 판단
    complex_keywords = ["설계", "분석", "아키텍처", "디버깅"]
    is_complex = any(keyword in task for keyword in complex_keywords)
    
    if is_complex or profile in ["complex", "research"]:
        plan.append({
            "step": 1,
            "tool": "sequential-thinking",
            "action": "structure",
            "reason": "Complex task detected"
        })
    
    plan.append({
        "step": len(plan) + 1,
        "tool": "zen",
        "method": "chat" if profile == "simple" else "thinkdeep",
        "model": "claude-opus-4-1",
        "reason": "Main execution"
    })
    
    if profile != "simple":
        plan.append({
            "step": len(plan) + 1,
            "tool": "memory",
            "action": "save",
            "reason": "Save to memory"
        })
    
    return plan

async def main():
    """메인 루프"""
    while True:
        try:
            # stdin에서 한 줄 읽기
            line = sys.stdin.readline()
            if not line:
                break
                
            # JSON 파싱
            try:
                request = json.loads(line.strip())
            except json.JSONDecodeError:
                continue
            
            # 요청 처리
            response = await handle_request(request)
            
            # 응답 출력
            print(json.dumps(response))
            sys.stdout.flush()
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            error_response = {
                "jsonrpc": "2.0",
                "error": {
                    "code": -32603,
                    "message": str(e)
                }
            }
            print(json.dumps(error_response))
            sys.stdout.flush()

if __name__ == "__main__":
    asyncio.run(main())