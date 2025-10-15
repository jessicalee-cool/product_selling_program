#!/usr/bin/env node
import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";

class ZenIntegratedServer {
  constructor() {
    this.sessionCounter = 0;
    this.executionHistory = [];
    console.error('🚀 Zen Integrated Server initialized');
  }

  createSessionId() {
    this.sessionCounter++;
    return `integrated_${Date.now()}_${this.sessionCounter}`;
  }

  isComplexTask(task) {
    const complexKeywords = ['설계', '아키텍처', '분석', '디버깅', '최적화', '구조'];
    return complexKeywords.some(keyword => task.includes(keyword));
  }

  selectModel(tokenUsage = 0) {
    if (tokenUsage > 150000) {
      return 'gemini-2.5-pro';
    }
    return 'claude-opus-4-1';
  }

  createExecutionPlan(task, profile, options = {}) {
    const sessionId = this.createSessionId();
    const steps = [];
    
    // 1. Sequential Thinking
    if (profile !== 'simple' && (this.isComplexTask(task) || profile === 'complex' || profile === 'research')) {
      steps.push({
        step: steps.length + 1,
        tool: 'sequential-thinking',
        action: 'structure',
        params: {
          thought: task,
          thoughtNumber: 1,
          totalThoughts: 3,
          nextThoughtNeeded: true
        },
        reason: '복잡한 작업으로 판단 - 구조화 필요'
      });
    }

    // 2. Zen 메인 작업
    const method = options.method || (
      profile === 'simple' ? 'chat' : 
      profile === 'complex' ? 'thinkdeep' : 
      profile === 'research' ? 'analyze' : 'chat'
    );
    
    const model = options.model || this.selectModel();
    
    steps.push({
      step: steps.length + 1,
      tool: 'zen',
      method: method,
      params: {
        prompt: task,
        continuation_id: sessionId,
        model: model
      },
      reason: `메인 작업 실행 (${method} 메서드, ${model} 모델)`
    });

    // 3. Memory 저장
    if (profile !== 'simple' && options.save_memory !== false) {
      steps.push({
        step: steps.length + 1,
        tool: 'memory',
        action: 'create_entities',
        params: {
          entities: [{
            name: task.substring(0, 50),
            entityType: 'Task',
            observations: [`Executed via ${profile} profile`]
          }]
        },
        reason: '작업 내용을 메모리에 저장'
      });
    }

    // 4. 체크포인트
    if ((profile === 'standard' || profile === 'complex' || profile === 'research') 
        && options.auto_checkpoint !== false) {
      steps.push({
        step: steps.length + 1,
        tool: 'memory-keeper',
        action: 'context_checkpoint',
        params: {
          name: `auto_${sessionId}`
        },
        reason: '자동 체크포인트 생성'
      });
    }

    const plan = {
      task,
      profile,
      sessionId,
      steps
    };

    this.executionHistory.push(plan);
    return plan;
  }

  processIntegratedExecute(input) {
    try {
      const { task, profile = 'standard', options = {} } = input;

      if (!task || typeof task !== 'string') {
        throw new Error('Invalid task: must be a non-empty string');
      }

      const validProfiles = ['simple', 'standard', 'complex', 'research'];
      if (!validProfiles.includes(profile)) {
        throw new Error(`Invalid profile: must be one of ${validProfiles.join(', ')}`);
      }

      const plan = this.createExecutionPlan(task, profile, options);

      // 실행 계획 콘솔 출력
      console.error('\n📋 Execution Plan Generated:');
      console.error('━'.repeat(50));
      plan.steps.forEach(step => {
        console.error(`Step ${step.step}: ${step.tool}${step.method ? `:${step.method}` : ''}`);
        console.error(`  └─ ${step.reason}`);
      });
      console.error('━'.repeat(50));

      return {
        content: [{
          type: "text",
          text: JSON.stringify({
            success: true,
            sessionId: plan.sessionId,
            task: plan.task,
            profile: plan.profile,
            execution_plan: plan.steps,
            message: `실행 계획이 준비되었습니다. ${plan.steps.length}개 단계를 순차적으로 실행하세요.`,
            instructions: options.dry_run ? 
              "Dry run 모드 - 실행 계획만 생성되었습니다." :
              "각 도구를 continuation_id와 함께 순차적으로 실행하세요."
          }, null, 2)
        }]
      };
    } catch (error) {
      return {
        content: [{
          type: "text",
          text: JSON.stringify({
            success: false,
            error: error.message || String(error)
          }, null, 2)
        }]
      };
    }
  }
}

async function main() {
  const server = new Server(
    {
      name: "zen-integrated-mcp",
      version: "1.0.0",
    },
    {
      capabilities: {
        tools: {},
      },
    }
  );

  const zenServer = new ZenIntegratedServer();

  // Tool handlers
  server.setRequestHandler(CallToolRequestSchema, async (request) => {
    if (request.params.name === "integrated_execute") {
      return zenServer.processIntegratedExecute(request.params.arguments);
    }
    throw new Error(`Unknown tool: ${request.params.name}`);
  });

  server.setRequestHandler(ListToolsRequestSchema, async () => {
    return {
      tools: [
        {
          name: "integrated_execute",
          description: "모든 MCP 도구를 자동으로 조율하여 실행하는 통합 도구",
          inputSchema: {
            type: "object",
            properties: {
              task: {
                type: "string",
                description: "실행할 작업 내용"
              },
              profile: {
                type: "string",
                enum: ["simple", "standard", "complex", "research"],
                default: "standard",
                description: "실행 프로필"
              },
              options: {
                type: "object",
                properties: {
                  method: {
                    type: "string",
                    description: "Zen 메서드"
                  },
                  model: {
                    type: "string",
                    description: "사용할 모델"
                  },
                  save_memory: {
                    type: "boolean",
                    default: true,
                    description: "메모리 저장 여부"
                  },
                  auto_checkpoint: {
                    type: "boolean",
                    default: true,
                    description: "자동 체크포인트"
                  },
                  dry_run: {
                    type: "boolean",
                    default: false,
                    description: "실행 계획만 생성"
                  }
                }
              }
            },
            required: ["task"],
          },
        },
      ],
    };
  });

  const transport = new StdioServerTransport();
  await server.connect(transport);
  
  console.error('✅ Zen Integrated MCP Server is running');
}

main().catch((error) => {
  console.error('Fatal error:', error);
  process.exit(1);
});