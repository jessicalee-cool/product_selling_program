#!/usr/bin/env node

const readline = require('readline');
const { spawn, exec } = require('child_process');
const path = require('path');

// Create readline interface
const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

// Log to stderr only
function log(msg) {
  process.stderr.write(`[ChatGPT MCP] ${msg}\n`);
}

log('Server starting with message sending capability...');

// Send message to ChatGPT using PowerShell
function sendMessageToChatGPT(message) {
  return new Promise((resolve, reject) => {
    const scriptPath = path.join('D:\\구매대행분석\\tools\\chatgpt-mcp', 'send_to_chatgpt.ps1');
    const command = `powershell -ExecutionPolicy Bypass -File "${scriptPath}" -Message "${message.replace(/"/g, '""')}"`;
    
    exec(command, (error, stdout, stderr) => {
      if (error) {
        log(`Error sending message: ${error.message}`);
        resolve(false);
      } else {
        log(`Message sent: ${stdout.trim()}`);
        resolve(stdout.trim() === 'SUCCESS');
      }
    });
  });
}

// Handle each line
rl.on('line', async (line) => {
  try {
    const req = JSON.parse(line);
    const id = req.id;
    const method = req.method || '';
    
    let result = {};
    
    // Handle different methods
    if (method === 'initialize') {
      result = {
        protocolVersion: '2025-06-18',
        capabilities: {
          tools: {}
        },
        serverInfo: {
          name: 'chatgpt-mcp',
          version: '2.0.0'
        }
      };
    } else if (method === 'tools/list') {
      result = {
        tools: [
          {
            name: 'open_chatgpt',
            description: 'Open ChatGPT Desktop Application',
            inputSchema: {
              type: 'object',
              properties: {},
              required: []
            }
          },
          {
            name: 'send_to_chatgpt',
            description: 'Send message to ChatGPT Desktop',
            inputSchema: {
              type: 'object',
              properties: {
                message: {
                  type: 'string',
                  description: 'Message to send to ChatGPT'
                }
              },
              required: ['message']
            }
          }
        ]
      };
    } else if (method === 'tools/call') {
      const params = req.params || {};
      
      if (params.name === 'open_chatgpt') {
        try {
          spawn('cmd', ['/c', 'start', 'chatgpt:'], {
            detached: true,
            stdio: 'ignore'
          });
          
          result = {
            content: [{
              type: 'text',
              text: 'ChatGPT Desktop opened successfully'
            }]
          };
          log('ChatGPT opened');
        } catch (err) {
          result = {
            content: [{
              type: 'text',
              text: `Failed to open ChatGPT: ${err.message}`
            }]
          };
        }
      } else if (params.name === 'send_to_chatgpt') {
        const message = params.arguments?.message || '';
        const success = await sendMessageToChatGPT(message);
        
        result = {
          content: [{
            type: 'text',
            text: success 
              ? `Message sent to ChatGPT: "${message}"` 
              : 'Failed to send message to ChatGPT'
          }]
        };
      }
    } else if (method.includes('notifications/')) {
      // Notifications don't need responses
      return;
    } else {
      result = {};
    }
    
    // Send response
    if (id !== undefined) {
      const response = {
        jsonrpc: '2.0',
        id: id,
        result: result
      };
      
      console.log(JSON.stringify(response));
    }
    
  } catch (err) {
    log(`Error processing request: ${err.message}`);
  }
});

// Handle errors
rl.on('error', (err) => {
  log(`Readline error: ${err.message}`);
});

// Keep process alive
process.stdin.resume();

log('Server ready with full ChatGPT integration');
