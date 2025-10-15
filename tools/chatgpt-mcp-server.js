#!/usr/bin/env node
/**
 * ChatGPT MCP Server for Claude
 * Based on S GPT's video method with Base64 encoding
 */

import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import { CallToolRequestSchema, ListToolsRequestSchema } from '@modelcontextprotocol/sdk/types.js';

class ChatGPTServer {
  constructor() {
    this.server = new Server(
      {
        name: 'chatgpt-server',
        version: '1.0.0',
      },
      {
        capabilities: {
          tools: {},
        },
      }
    );

    this.setupHandlers();
  }

  setupHandlers() {
    // Tool 목록 제공
    this.server.setRequestHandler(ListToolsRequestSchema, async () => ({
      tools: [
        {
          name: 'send_to_chatgpt',
          description: 'Send message to ChatGPT (supports Korean via Base64)',
          inputSchema: {
            type: 'object',
            properties: {
              message: {
                type: 'string',
                description: 'Message to send to ChatGPT',
              },
              useBase64: {
                type: 'boolean',
                description: 'Use Base64 encoding for Korean text',
                default: true,
              },
            },
            required: ['message'],
          },
        },
        {
          name: 'open_chatgpt',
          description: 'Open ChatGPT in browser',
          inputSchema: {
            type: 'object',
            properties: {},
          },
        },
      ],
    }));

    // Tool 실행
    this.server.setRequestHandler(CallToolRequestSchema, async (request) => {
      const { name, arguments: args } = request.params;

      switch (name) {
        case 'send_to_chatgpt':
          return await this.sendToChatGPT(args);
        case 'open_chatgpt':
          return await this.openChatGPT();
        default:
          throw new Error(`Unknown tool: ${name}`);
      }
    });
  }

  async sendToChatGPT(args) {
    const { message, useBase64 = true } = args;
    
    let processedMessage = message;
    
    // Base64 인코딩 (한국어 지원)
    if (useBase64) {
      const encoded = Buffer.from(message, 'utf-8').toString('base64');
      processedMessage = `Base64: ${encoded}`;
      
      console.error('[Base64 Encoded]:', processedMessage.substring(0, 50) + '...');
    }

    return {
      content: [
        {
          type: 'text',
          text: `Message prepared for ChatGPT: ${processedMessage.substring(0, 100)}...
          
Please copy and paste this into ChatGPT:
${processedMessage}`,
        },
      ],
    };
  }

  async openChatGPT() {
    try {
      // Windows에서 브라우저 열기
      const { exec } = await import('child_process');
      exec('start https://chatgpt.com');
      
      return {
        content: [
          {
            type: 'text',
            text: 'ChatGPT opened in browser. Please ensure you are logged in.',
          },
        ],
      };
    } catch (error) {
      return {
        content: [
          {
            type: 'text',
            text: `Error opening browser: ${error.message}`,
          },
        ],
        isError: true,
      };
    }
  }

  async run() {
    const transport = new StdioServerTransport();
    await this.server.connect(transport);
    console.error('ChatGPT MCP Server running with Base64 support');
  }
}

const server = new ChatGPTServer();
server.run().catch(console.error);