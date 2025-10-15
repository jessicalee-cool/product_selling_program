// test_agenthub_connection.js
// AgentHub MCP 연결 테스트 스크립트

const { spawn } = require('child_process');
const path = require('path');

console.log('🔗 AgentHub MCP Connection Test');
console.log('================================\n');

// 1. MCP Server 실행 테스트
console.log('1. Testing MCP Server...');
const mcpServer = spawn('node', ['D:\\ZenMCPServer\\mcp-server.js'], {
    stdio: ['pipe', 'pipe', 'pipe'],
    shell: true
});

// MCP 프로토콜 초기화 메시지 전송
const initMessage = JSON.stringify({
    jsonrpc: "2.0",
    method: "initialize",
    params: {
        protocolVersion: "2024.11.05",
        capabilities: {}
    },
    id: 1
}) + '\n';

mcpServer.stdin.write(initMessage);

// 응답 처리
mcpServer.stdout.on('data', (data) => {
    console.log('✅ MCP Server Response:', data.toString());
});

mcpServer.stderr.on('data', (data) => {
    console.error('❌ MCP Server Error:', data.toString());
});

// 5초 후 테스트 종료
setTimeout(() => {
    console.log('\n2. Testing Claude Desktop Integration...');
    console.log('📋 Please add the following to your claude_desktop_config.json:\n');
    console.log(JSON.stringify({
        "agenthub": {
            "command": "node",
            "args": ["D:\\ZenMCPServer\\mcp-server.js"],
            "env": {
                "NODE_ENV": "production"
            }
        }
    }, null, 2));
    
    console.log('\n3. After adding the config:');
    console.log('   - Restart Claude Desktop');
    console.log('   - Type: agenthub:chat("Hello")');
    console.log('   - You should see Gemini CLI response!\n');
    
    mcpServer.kill();
    process.exit(0);
}, 5000);
