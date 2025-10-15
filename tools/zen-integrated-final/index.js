#!/usr/bin/env node

// 순수 Node.js로 작성된 MCP 서버 (외부 의존성 없음)

const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

class ZenIntegratedMinimal {
  constructor() {
    this.sessionCounter = 0;
  }

  async handleRequest(request) {
    const method = request.method;
    const id = request.id;

    if (method === 'initialize') {
      return {
        jsonrpc: '2.0',
        id: id,
        result: {
          protocolVersion: '1.0.0',
          capabilities: {
            tools: {}
          },
          serverInfo: {
            name: 'zen-integrated',
            version: '1.0.0'
          }
        }
      };
    }

    if (method === 'tools/list') {
      return {
        jsonrpc: '2.0',
        id: id,
        result: {
          tools: [{
            name: 'integrated_execute',
            description: 'Execute integrated MCP workflow',
            inputSchema: {
              type: 'object',
              properties: {
                task: { type: 'string' },
                profile: { type: 'string', default: 'standard' }
              },
              required: ['task']
            }
          }]
        }
      };
    }

    if (method === 'tools/call') {
      const params = request.params || {};
      const name = params.name;
      
      if (name === 'integrated_execute') {
        const args = params.arguments || {};
        const task = args.task || 'No task';
        const profile = args.profile || 'standard';
        
        const sessionId = `integrated_${Date.now()}_${++this.sessionCounter}`;
        const steps = this.createPlan(task, profile);
        
        return {
          jsonrpc: '2.0',
          id: id,
          result: {
            content: [{
              type: 'text',
              text: JSON.stringify({
                sessionId: sessionId,
                task: task,
                profile: profile,
                execution_plan: steps,
                message: 'Execution plan ready'
              }, null, 2)
            }]
          }
        };
      }
    }

    return {
      jsonrpc: '2.0',
      id: id,
      error: {
        code: -32601,
        message: 'Method not found'
      }
    };
  }

  createPlan(task, profile) {
    const steps = [];
    const isComplex = ['설계', '분석', '디버깅'].some(k => task.includes(k));
    
    if (isComplex || profile === 'complex') {
      steps.push({
        step: 1,
        tool: 'sequential-thinking',
        action: 'structure',
        reason: 'Complex task detected'
      });
    }
    
    steps.push({
      step: steps.length + 1,
      tool: 'zen',
      method: profile === 'simple' ? 'chat' : 'thinkdeep',
      reason: 'Main execution'
    });
    
    if (profile !== 'simple') {
      steps.push({
        step: steps.length + 1,
        tool: 'memory',
        action: 'save',
        reason: 'Save to memory'
      });
    }
    
    return steps;
  }
}

// Main execution
const server = new ZenIntegratedMinimal();

rl.on('line', async (line) => {
  try {
    const request = JSON.parse(line);
    const response = await server.handleRequest(request);
    console.log(JSON.stringify(response));
  } catch (error) {
    console.log(JSON.stringify({
      jsonrpc: '2.0',
      error: {
        code: -32700,
        message: 'Parse error'
      }
    }));
  }
});

process.stderr.write('Zen Integrated Server started\n');