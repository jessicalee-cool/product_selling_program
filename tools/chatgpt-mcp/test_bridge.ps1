# ChatGPT Test Script
# UTF-8 BOM

Write-Host "ChatGPT Bridge Test" -ForegroundColor Green
Write-Host "===================" -ForegroundColor Green

# Test 1: Send message only
Write-Host "" 
Write-Host "[Test 1] Send Message" -ForegroundColor Yellow
$result = & "D:\구매대행분석\tools\chatgpt-mcp\chatgpt_bridge.ps1" -Message "Hello ChatGPT!" -Mode "send_only"
Write-Host $result

# Wait
Start-Sleep -Seconds 3

# Test 2: Receive response only  
Write-Host ""
Write-Host "[Test 2] Receive Response" -ForegroundColor Yellow
$result = & "D:\구매대행분석\tools\chatgpt-mcp\chatgpt_bridge.ps1" -Mode "receive_only"
Write-Host $result

# Test 3: Two-way communication
Write-Host ""
Write-Host "[Test 3] Two-way Chat" -ForegroundColor Yellow
$result = & "D:\구매대행분석\tools\chatgpt-mcp\chatgpt_bridge.ps1" -Message "What is 1+1?" -Mode "send_receive"
Write-Host $result

Write-Host ""
Write-Host "Test Complete!" -ForegroundColor Green
