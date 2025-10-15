"""
Quick Test - ChatGPT Browser Login Check
"""
from selenium import webdriver
from selenium.webdriver.common.by import By
import time

print("Opening Chrome with existing profile...")
options = webdriver.ChromeOptions()
options.add_argument(r"user-data-dir=C:\Users\agrip\AppData\Local\Google\Chrome\User Data")
options.add_argument("profile-directory=Default")
options.add_experimental_option('excludeSwitches', ['enable-logging'])

driver = webdriver.Chrome(options=options)
print("Opening ChatGPT...")
driver.get("https://chat.openai.com")
time.sleep(5)

# Check if logged in
try:
    # Look for textarea (logged in) or login button (not logged in)
    textarea = driver.find_elements(By.CSS_SELECTOR, "textarea")
    if textarea:
        print("✅ SUCCESS: Already logged in to ChatGPT!")
        print("You can now restart Claude Desktop to use the chatgpt MCP.")
    else:
        login_btn = driver.find_elements(By.XPATH, "//button[contains(text(), 'Log in')]")
        if login_btn:
            print("⚠️ Not logged in. Please log in manually in the browser.")
            print("After logging in, press Enter here...")
            input()
        else:
            print("❓ Cannot determine login status")
except Exception as e:
    print(f"Error: {e}")

print("\nClosing browser in 3 seconds...")
time.sleep(3)
driver.quit()
print("Done!")
