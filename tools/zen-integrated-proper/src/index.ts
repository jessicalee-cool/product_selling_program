#!/usr/bin/env node
import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";
import chalk from 'chalk';

interface ExecutionStep {
  step: number;
  tool: string;
  method?: string;
  action?: string;
  params?: Record<string, any>;
  reason: string;
}

interface ExecutionPlan {
  task: string;
  profile: string;
  sessionId: string;
  steps: ExecutionStep[];
}

class ZenIntegratedServer {
  private sessionCounter = 0;
  private executionHistory: ExecutionPlan[] = [];

  constructor() {
    console.error(chalk.green('🚀 Zen Integrated Server initialized'));
  }

  private createSessionId(): string {
    this.sessionCounter++;
    return `integrated_${Date.now()}_${this.sessionCounter}`;
  }

  private isComplexTask(task: string): boolean {
    const complexKeywords = ['설계', '아키텍처', '분석', '디버깅', '최적화', '구조'];
    return complexKeywords.some(keyword => task.includes(keyword));
  }

  private selectModel(tokenUsage: number = 0): string {
    // 토큰 사용량에 따른 모델 선택
    if (tokenUsage > 150000) {
      return 'gemini-2.5-pro';
    }
    return 'claude-opus-4-1';
  }

  private createExecutionPlan(task: string, profile: string, options: any = {}): ExecutionPlan {
    const sessionId = this.createSessionId();
    const steps: ExecutionStep[] = [];
    
    // 1. Sequential Thinking (복잡한 작업인 경우)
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

    // 2. 메인 작업 (Zen)
    const method = options.method || (profile === 'simple' ? 'chat' : 
                                     profile === 'complex' ? 'thinkdeep' : 
                                     profile === 'research' ? 'analyze' : 'chat');
    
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

    // 3. Memory 저장 (simple 제외)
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

    // 4. 체크포인트 (standard 이상)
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

    const plan: ExecutionPlan = {
      task,
      profile,
      sessionId,
      steps
    };

    this.executionHistory.push(plan);
    return plan;
  }

  processIntegratedExecute(input: any) {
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

      // 콘솔에 실행 계획 표시
      console.error(chalk.blue('\n📋 Execution Plan Generated:'));
      console.error(chalk.gray('━'.repeat(50)));
      plan.steps.forEach(step => {
        console.error(chalk.yellow(`Step ${step.step}:`) + ` ${step.tool}${step.method ? `:${step.method}` : ''}`);
        console.error(chalk.gray(`  └─ ${step.reason}`));
      });
      console.error(chalk.gray('━'.repeat(50)));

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
            error: error instanceof Error ? error.message : String(error)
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
                description: "실행 프로필 (simple: 간단, standard: 표준, complex: 복잡, research: 연구)"
              },
              options: {
                type: "object",
                properties: {
                  method: {
                    type: "string",
                    description: "Zen 메서드 (chat, thinkdeep, analyze, debug 등)"
                  },
                  model: {
                    type: "string",
                    description: "사용할 모델 (기본: 자동 선택)"
                  },
                  save_memory: {
                    type: "boolean",
                    default: true,
                    description: "메모리 저장 여부"
                  },
                  auto_checkpoint: {
                    type: "boolean",
                    default: true,
                    description: "자동 체크포인트 생성 여부"
                  },
                  dry_run: {
                    type: "boolean",
                    default: false,
                    description: "실행 계획만 생성 (실제 실행하지 않음)"
                  }
                },
                description: "추가 옵션"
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
  
  console.error(chalk.green('✅ Zen Integrated MCP Server is running'));
}

main().catch((error) => {
  console.error(chalk.red('Fatal error:'), error);
  process.exit(1);
});