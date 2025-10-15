"""Gemini CLI 2.5 Pro Direct Test"""
import sys
import subprocess

# Gemini CLI 직접 실행
gemini_cmd = r"C:\Users\agrip\AppData\Roaming\npm\gemini.cmd"
prompt = "Hello! Please tell me: 1) Which model version you are (2.5 pro?), 2) Confirm you're running via CLI not API"

print("=" * 60)
print("Direct Gemini CLI 2.5 Pro Test")
print("=" * 60)

# 실행
result = subprocess.run(
    [gemini_cmd, '-m', 'gemini-2.5-pro', '-p', prompt],
    capture_output=True,
    text=True,
    timeout=30
)

print("\nResponse:")
print("-" * 40)
print(result.stdout)
if result.stderr:
    print("\nErrors:")
    print(result.stderr)
print("-" * 40)

print("\nTest completed!")
