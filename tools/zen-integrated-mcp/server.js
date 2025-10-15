#!/usr/bin/env node
/**
 * Zen Integrated MCP Server
 * 모든 MCP를 통합 관리하는 서버
 */

import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';

const server = new Server(
  {
    name: 'zen-integrated',
    version: '1.0.0',
  },
  {
    capabilities: {
      tools: {}
    }
  }
);

// 통합 실행 도구
server.setRequestHandler('tools/call', async (request) => {
  const { name, arguments: args } = request.params;
  
  if (name === 'integrated_execute') {
    // 통합 실행 로직
    const { task, options = {} } = args;
    const sessionId = `integrated-${Date.now()}`;
    
    const steps = [];
    
    // 1. Sequential Thinking (복잡한 작업)
    if (task.includes('설계') || task.includes('분석')) {
      steps.push({
        tool: 'sequential-thinking',
        action: 'structure',
        prompt: task
      });
    }
    
    // 2. Zen 실행
    steps.push({
      tool: 'zen',
      method: options.method || 'chat',
      prompt: task,
      continuation_id: sessionId
    });
    
    // 3. Memory 저장
    if (options.saveToMemory) {
      steps.push({
        tool: 'memory',
        action: 'save',
        data: task
      });
    }
    
    // 4. Checkpoint
    if (options.checkpoint) {
      steps.push({
        tool: 'memory-keeper',
        action: 'checkpoint'
      });
    }
    
    return {
      content: [
        {
          type: 'text',
          text: JSON.stringify({
            sessionId,
            steps,
            message: '통합 실행 계획이 준비되었습니다. 각 도구를 순차적으로 실행하세요.'
          }, null, 2)
        }
      ]
    };
  }
  
  return {
    error: {
      code: -32601,
      message: `Unknown tool: ${name}`
    }
  };
});

// 도구 목록
server.setRequestHandler('tools/list', async () => {
  return {
    tools: [
      {
        name: 'integrated_execute',
        description: '모든 MCP를 통합하여 실행',
        inputSchema: {
          type: 'object',
          properties: {
            task: {
              type: 'string',
              description: '실행할 작업'
            },
            options: {
              type: 'object',
              properties: {
                method: { type: 'string' },
                saveToMemory: { type: 'boolean' },
                checkpoint: { type: 'boolean' },
                model: { type: 'string' }
              }
            }
          },
          required: ['task']
        }
      }
    ]
  };
});

// 서버 시작
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
}

main().catch(console.error);