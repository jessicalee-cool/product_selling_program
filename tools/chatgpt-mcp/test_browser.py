"""
Test Browser Automation Standalone
"""
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

print("=== ChatGPT Browser Test ===")

# Setup Chrome
options = webdriver.ChromeOptions()
options.add_argument(r"user-data-dir=C:\Users\agrip\AppData\Local\Google\Chrome\User Data")
options.add_experimental_option('excludeSwitches', ['enable-logging'])

print("Starting Chrome...")
driver = webdriver.Chrome(options=options)

print("Opening ChatGPT...")
driver.get("https://chat.openai.com")
time.sleep(3)

print("Finding input field...")
try:
    textarea = driver.find_element(By.CSS_SELECTOR, "textarea")
    print("✓ Input field found")
    
    print("Sending message: 'What is 2+2?'")
    textarea.clear()
    textarea.send_keys("What is 2+2?")
    textarea.send_keys(Keys.RETURN)
    
    print("Waiting for response...")
    time.sleep(5)
    
    # Get response
    messages = driver.find_elements(By.CSS_SELECTOR, "[data-message-author-role='assistant']")
    if messages:
        response = messages[-1].text
        print(f"✓ Response: {response[:100]}...")
    else:
        print("✗ No response found")
        
except Exception as e:
    print(f"✗ Error: {e}")

print("\nTest complete. Browser will close in 5 seconds...")
time.sleep(5)
driver.quit()
