#!/usr/bin/env node

const readline = require('readline');
const { spawn } = require('child_process');

// Log to stderr for debugging
function log(message) {
  process.stderr.write(`[ChatGPT MCP] ${message}\n`);
}

log('Server starting...');

// Create readline interface
const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

// Handle incoming messages
rl.on('line', (line) => {
  try