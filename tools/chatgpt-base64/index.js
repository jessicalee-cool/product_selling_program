import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import { 
  CallToolRequestSchema, 
  ListToolsRequestSchema 
} from '@modelcontextprotocol/sdk/types.js';

const server = new Server(
  {
    name: 'chatgpt-base64',
    version: '1.0.0',
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

// Tool 목록
server.setRequestHandler(ListToolsRequestSchema, async () => ({
  tools: [
    {
      name: 'send_to_chatgpt',
      description: 'Send message to ChatGPT with Base64 encoding for Korean',
      inputSchema: {
        type: 'object',
        properties: {
          message: {
            type: 'string',
            description: 'Message to send to ChatGPT',
          },
        },
        required: ['message'],
      },
    },
  ],
}));

// Tool 실행
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;
  
  if (name === 'send_to_chatgpt') {
    const message = args.message;
    
    // 한국어 감지 및 Base64 인코딩
    const hasKorean = /[ㄱ-ㅎ|ㅏ-ㅣ|가-힣]/.test(message);
    let output;
    
    if (hasKorean) {
      const encoded = Buffer.from(message, 'utf-8').toString('base64');
      output = `Base64: ${encoded}`;
    } else {
      output = message;
    }
    
    return {
      content: [
        {
          type: 'text',
          text: `ChatGPT에 전송할 메시지:\n\n${output}\n\n(이 메시지를 복사해서 ChatGPT에 붙여넣으세요)`,
        },
      ],
    };
  }
  
  throw new Error(`Unknown tool: ${name}`);
});

// 서버 시작
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error('ChatGPT Base64 MCP Server running');
}

main().catch(console.error);
