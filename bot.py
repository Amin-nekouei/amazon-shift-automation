import os
import requests
import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import time
from webdriver_manager.chrome import ChromeDriverManager

load_dotenv()

# --- تنظیمات تلگرام ---
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = int(os.getenv("CHAT_ID"))

# --- Email config ---
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_APP_PASSWORD = os.getenv("EMAIL_APP_PASSWORD")


def send_email_notification(subject, body):
    try:
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = "aminnekouei@gmail.com"
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_ADDRESS, EMAIL_APP_PASSWORD)
            server.send_message(msg)
        print("Email sent!")
    except Exception as e:
        print(f"Email Error: {e}")


def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": text}

    try:
        response = requests.post(url, data=data, timeout=10)
        print(response.text)
    except Exception as e:
        print(f"Telegram Error: {e}")


def telegram_status_callback(message):
    print(message)
    send_telegram_message(message)


def run_bot(
    location_config,
    preferences,
    stop_flag=None,
    status_callback=telegram_status_callback,
):
    driver = None
    applied = False

    try:
        chrome_options = Options()
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option("useAutomationExtension", False)
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--start-maximized")
        # chrome_options.add_argument("--headless")
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument("--remote-debugging-port=9222")
        prefs = {
            "profile.default_content_setting_values.geolocation": 2,
            "permissions.default.geolocation": 2,
        }
        chrome_options.add_experimental_option("prefs", prefs)

        driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()), options=chrome_options
        )

        wait = WebDriverWait(driver, 10)

        job_found = False
        banners_checked = False

        while not (stop_flag and stop_flag.is_set()):
            try:
                driver.get(location_config["job_url"])
                time.sleep(1.5)

                if "chrome-error://" in driver.current_url or "ERR_" in driver.page_source[:500]:
                    status_callback("Page failed to load (server timeout). Waiting 15s before retry...")
                    time.sleep(15)
                    continue

                if not banners_checked:
                    try:
                        consent_btn = WebDriverWait(driver, 2).until(
                            EC.element_to_be_clickable(
                                (
                                    By.CSS_SELECTOR,
                                    "button[data-test-id='consentBtn'], button[id*='cookie'], button[aria-label*='Accept']",
                                )
                            )
                        )
                        driver.execute_script("arguments[0].click();", consent_btn)
                        status_callback("Cookie banner closed! 🍪")
                        time.sleep(1)
                    except:
                        status_callback("No cookie banner found, proceeding...")

                    try:
                        close_btn = WebDriverWait(driver, 2).until(
                            EC.element_to_be_clickable(
                                (By.CLASS_NAME, "guidedSearchCloseButton")
                            )
                        )
                        driver.execute_script("arguments[0].click();", close_btn)
                        status_callback("Popup closed in milliseconds! ⚡")
                    except:
                        status_callback("Popup already closed or not found.")

                    banners_checked = True

                location_input = wait.until(
                    EC.element_to_be_clickable((By.ID, "zipcode-nav-search"))
                )

                location_input.send_keys(Keys.CONTROL + "a")
                location_input.send_keys(Keys.BACKSPACE)
                location_input.send_keys(location_config["city"])
                location_input.send_keys(Keys.ENTER)
                time.sleep(1)

                job_clicked = driver.execute_script("""
                    let jobTitles = Array.from(document.querySelectorAll('h3, strong'));
                    let searchString = 'warehouse associate'.toLowerCase();
                    let targetJob = jobTitles.find(x =>
                        x.textContent.toLowerCase().includes(searchString)
                    );
                    if (targetJob) {
                        targetJob.dispatchEvent(new MouseEvent('click', {
                            view: window,
                            bubbles: true,
                            cancelable: true
                        }));
                        return true;
                    }
                    return false;
                """)

                if not job_clicked:
                    status_callback("No job card found on this page, retrying...")
                    continue

                status_callback("Job card clicked! ✅")
                send_email_notification(
                    subject="Amazon Shift Found!",
                    body=f"A shift was found and clicked for {location_config['city']}.\nURL: {location_config['job_url']}"
                )
                job_found = True

                time.sleep(2)

                try:
                    select_btn = WebDriverWait(driver, 10).until(
                        EC.element_to_be_clickable(
                            (
                                By.CSS_SELECTOR,
                                "button[data-test-id='jobDetailSelectScheduleButton']",
                            )
                        )
                    )
                    driver.execute_script("arguments[0].click();", select_btn)
                    status_callback("Select Schedule clicked! ✅")
                    time.sleep(1)
                except Exception as e:
                    status_callback(f"Select Schedule not found: {e}")

                try:
                    apply_btn = WebDriverWait(driver, 10).until(
                        EC.element_to_be_clickable(
                            (
                                By.CSS_SELECTOR,
                                "button[data-test-id='ScheduleCardSelectScheduleLink']",
                            )
                        )
                    )
                    driver.execute_script("arguments[0].click();", apply_btn)
                    status_callback("Apply button clicked! 🚀")

                    job_found = True
                    applied = True

                    return True

                except Exception as e:
                    status_callback(f"Apply button not found: {e}")

                continue

            except Exception as e:
                status_callback(f"Retrying... ({str(e)})")
                driver.get(location_config["job_url"])
                time.sleep(5)
                continue

        return job_found

    finally:
        if driver and not applied:
            driver.quit()
