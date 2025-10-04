# otp_monitor_all_in_one.py  (fixed login flow)
import re
import time
import logging
import requests
import sys

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

try:
    import pycountry # type: ignore
except Exception:
    pycountry = None

# ======= تعديل القيم هنا قبل التشغيل =======
BOT_TOKEN = "8246586497:AAGPxX4WwLa4wd7uSUxSDghwHBy0190btzY"
CHAT_ID = "@TmArabs"
PANEL_LOGIN_URL = "http://51.89.99.105/NumberPanel/login"
PANEL_SMS_URL = "http://51.89.99.105/NumberPanel/client/SMSCDRStats"
PANEL_USER = "Arabs123"
PANEL_PASS = "Arabs123"
# ==========================================

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger("OTPMonitorAllInOne")


def country_hint_to_flag_and_name(hint: str):
    if not hint:
        return "🌍", ""
    cleaned = re.split(r"[-:/()|,]", hint)[0].strip()
    alpha2 = None
    display = cleaned
    if pycountry:
        try:
            if len(cleaned) == 2 and cleaned.isalpha():
                alpha2 = cleaned.upper()
                c = pycountry.countries.get(alpha_2=alpha2)
                if c:
                    display = getattr(c, "name", display)
            else:
                try:
                    c = pycountry.countries.lookup(cleaned)
                    alpha2 = getattr(c, "alpha_2", None)
                    display = getattr(c, "name", display)
                except Exception:
                    try:
                        c = pycountry.countries.search_fuzzy(cleaned)[0]
                        alpha2 = getattr(c, "alpha_2", None)
                        display = getattr(c, "name", display)
                    except Exception:
                        pass
        except Exception:
            alpha2 = None
    aliases = {
    # Arab Countries
    "egypt": "🇪🇬", "masr": "🇪🇬", "eg": "🇪🇬",
    "saudi": "🇸🇦", "saudi arabia": "🇸🇦", "ksa": "🇸🇦", "sa": "🇸🇦",
    "uae": "🇦🇪", "united arab emirates": "🇦🇪", "emirates": "🇦🇪", "ae": "🇦🇪",
    "qatar": "🇶🇦", "qa": "🇶🇦",
    "kuwait": "🇰🇼", "kw": "🇰🇼",
    "bahrain": "🇧🇭", "bh": "🇧🇭",
    "oman": "🇴🇲", "om": "🇴🇲",
    "jordan": "🇯🇴", "jo": "🇯🇴",
    "lebanon": "🇱🇧", "lb": "🇱🇧",
    "palestine": "🇵🇸", "ps": "🇵🇸",
    "syria": "🇸🇾", "sy": "🇸🇾",
    "yemen": "🇾🇪", "ye": "🇾🇪",
    "iraq": "🇮🇶", "iq": "🇮🇶",
    "algeria": "🇩🇿", "dz": "🇩🇿",
    "morocco": "🇲🇦", "ma": "🇲🇦",
    "tunisia": "🇹🇳", "tn": "🇹🇳",
    "libya": "🇱🇾", "ly": "🇱🇾",
    "sudan": "🇸🇩", "sd": "🇸🇩",
    "mauritania": "🇲🇷", "mr": "🇲🇷",
    "djibouti": "🇩🇯", "dj": "🇩🇯",
    "comoros": "🇰🇲", "km": "🇰🇲",
    "somalia": "🇸🇴", "so": "🇸🇴",

    # International Countries
    "usa": "🇺🇸", "united states": "🇺🇸", "us": "🇺🇸",
    "uk": "🇬🇧", "united kingdom": "🇬🇧", "gb": "🇬🇧",
    "canada": "🇨🇦", "ca": "🇨🇦",
    "australia": "🇦🇺", "au": "🇦🇺",
    "germany": "🇩🇪", "de": "🇩🇪",
    "france": "🇫🇷", "fr": "🇫🇷",
    "italy": "🇮🇹", "it": "🇮🇹",
    "spain": "🇪🇸", "es": "🇪🇸",
    "china": "🇨🇳", "cn": "🇨🇳",
    "japan": "🇯🇵", "jp": "🇯🇵",
    "korea": "🇰🇷", "kr": "🇰🇷",
    "india": "🇮🇳", "in": "🇮🇳",
    "pakistan": "🇵🇰", "pk": "🇵🇰",
    "bangladesh": "🇧🇩", "bd": "🇧🇩",
    "russia": "🇷🇺", "ru": "🇷🇺",
    "brazil": "🇧🇷", "br": "🇧🇷",
    "mexico": "🇲🇽", "mx": "🇲🇽",
    "turkey": "🇹🇷", "tr": "🇹🇷",
    "iran": "🇮🇷", "ir": "🇮🇷",
    "indonesia": "🇮🇩", "id": "🇮🇩",
    "philippines": "🇵🇭", "ph": "🇵🇭",
    "vietnam": "🇻🇳", "vn": "🇻🇳",
    "thailand": "🇹🇭", "th": "🇹🇭",
    "malaysia": "🇲🇾", "my": "🇲🇾",
    "singapore": "🇸🇬", "sg": "🇸🇬",
    "israel": "🇮🇱", "il": "🇮🇱",
    "ukraine": "🇺🇦", "ua": "🇺🇦",
    "poland": "🇵🇱", "pl": "🇵🇱",
    "netherlands": "🇳🇱", "nl": "🇳🇱",
    "belgium": "🇧🇪", "be": "🇧🇪",
    "sweden": "🇸🇪", "se": "🇸🇪",
    "norway": "🇳🇴", "no": "🇳🇴",
    "finland": "🇫🇮", "fi": "🇫🇮",
    "denmark": "🇩🇰", "dk": "🇩🇰",
    "switzerland": "🇨🇭", "ch": "🇨🇭",
    "austria": "🇦🇹", "at": "🇦🇹",
    "greece": "🇬🇷", "gr": "🇬🇷",
    "portugal": "🇵🇹", "pt": "🇵🇹",
    "ireland": "🇮🇪", "ie": "🇮🇪",
    "argentina": "🇦🇷", "ar": "🇦🇷",
    "chile": "🇨🇱", "cl": "🇨🇱",
    "colombia": "🇨🇴", "co": "🇨🇴",
    "peru": "🇵🇪", "pe": "🇵🇪",
    "venezuela": "🇻🇪", "ve": "🇻🇪",
    "south africa": "🇿🇦", "za": "🇿🇦",
    "nigeria": "🇳🇬", "ng": "🇳🇬",
    "ghana": "🇬🇭", "gh": "🇬🇭",
    "kenya": "🇰🇪", "ke": "🇰🇪",
    "ethiopia": "🇪🇹", "et": "🇪🇹",
    "kazakhstan": "🇰🇿", "kz": "🇰🇿",
    "uzbekistan": "🇺🇿", "uz": "🇺🇿",
    "azerbaijan": "🇦🇿", "az": "🇦🇿",
}
    if not alpha2:
        for k, v in aliases.items():
            if k.lower() in cleaned.lower() or cleaned.lower() in k.lower():
                alpha2 = v
                if pycountry:
                    try:
                        c = pycountry.countries.get(alpha_2=alpha2)
                        if c:
                            display = getattr(c, "name", display)
                    except Exception:
                        pass
                break
    if not alpha2:
        return "🌍", display
    try:
        flag = "".join(chr(ord(ch) + 127397) for ch in alpha2.upper())
    except Exception:
        flag = "🌍"
    return flag, display


def send_telegram_message(text: str):
    if not BOT_TOKEN:
        logger.error("BOT TOKEN missing")
        return False
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"}
    try:
        r = requests.post(url, data=payload, timeout=15)
        if r.status_code == 200:
            logger.info("📨 Message sent to Telegram")
            return True
        else:
            logger.error(f"❌ Telegram send failed: {r.status_code} - {r.text}")
            return False
    except Exception as e:
        logger.error(f"❌ Telegram error: {e}")
        return False


def solve_captcha_by_page_text(driver):
    try:
        body_text = driver.execute_script("return document.body.innerText || ''")
    except Exception:
        try:
            body_text = driver.find_element(By.TAG_NAME, "body").text
        except Exception:
            body_text = ""
    nums = re.findall(r"\b\d+\b", body_text)
    small = [int(n) for n in nums if 0 <= int(n) <= 20]
    if not small:
        return None
    total = sum(small)
    logger.info(f"🧮 Captcha numbers found: {small} -> sum = {total}")
    return str(total)


def try_fill_captcha_inputs(driver, value: str) -> bool:
    """
    يحاول يعبّي قيمة الكابتشا في أي input محتمل (name/id/placeholder أو input بعد label)
    يرجع True لو عَبَّى حاجة
    """
    if not value:
        return False
    tried = []
    # قوائم محاولات بحث
    xpaths = [
        "//input[contains(translate(@name,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'captcha')]",
        "//input[contains(translate(@id,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'captcha')]",
        "//input[contains(translate(@placeholder,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'captcha')]",
        "//label[contains(translate(.,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'what is')]/following::input[1]",
        "//input[@type='number' or @type='tel']",
        "//input[@type='text']"
    ]
    for xp in xpaths:
        try:
            els = driver.find_elements(By.XPATH, xp)
            for el in els:
                try:
                    el.clear()
                    el.send_keys(value)
                    logger.info(f"✏️ Filled a captcha input by xpath: {xp} with {value}")
                    return True
                except Exception:
                    continue
        except Exception:
            continue
    # برضه نجرب بالاسم والصريح
    names = ["captcha", "sum", "answer", "security", "math"]
    for n in names:
        try:
            els = driver.find_elements(By.NAME, n)
            for el in els:
                try:
                    el.clear()
                    el.send_keys(value)
                    logger.info(f"✏️ Filled captcha input by name: {n} with {value}")
                    return True
                except Exception:
                    continue
        except Exception:
            continue
    return False


class OTPMonitor:
    def __init__(self, headless=False):
        self.headless = headless
        self.driver = None
        self.processed = set()

    def setup_driver(self):
        options = Options()
        if self.headless:
            options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("user-agent=Mozilla/5.0")
        try:
            self.driver = webdriver.Chrome(options=options)
        except Exception as e:
            logger.error("Chrome WebDriver error: " + str(e))
            sys.exit(1)
        self.driver.implicitly_wait(8)
        logger.info("✅ WebDriver started")

    def is_logged_in(self):
        try:
            cur = self.driver.current_url.lower()
            if "/numberpanel" in cur and "login" not in cur:
                return True
            # لو وصلنا لصفحة sms مباشرة
            if "smscdrstats" in cur:
                return True
            # ممكن نبحث عن عنصر يدل على لوحة (تقدر تعدل لو فيه عنصر معين في موقعك)
            try:
                if self.driver.find_elements(By.XPATH, "//*[contains(translate(.,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'logout') or contains(translate(@id,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'logout')]"):
                    return True
            except Exception:
                pass
        except Exception:
            pass
        return False

    def login(self):
        driver = self.driver
        driver.get(PANEL_LOGIN_URL)
        logger.info("🔐 Opening login page...")

        # try fill username/password by a few selectors
        filled_user = False
        try:
            # common: name=username, name=password
            u = driver.find_element(By.NAME, "username")
            p = driver.find_element(By.NAME, "password")
            u.clear(); u.send_keys(PANEL_USER)
            p.clear(); p.send_keys(PANEL_PASS)
            filled_user = True
            logger.info("✏️ Filled username & password (by name)")
        except Exception:
            # try other heuristics
            try:
                u = driver.find_element(By.XPATH, "//input[contains(translate(@placeholder,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'user') or contains(translate(@id,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'user')]")
                p = driver.find_element(By.XPATH, "//input[@type='password']")
                u.clear(); u.send_keys(PANEL_USER)
                p.clear(); p.send_keys(PANEL_PASS)
                filled_user = True
                logger.info("✏️ Filled username & password (by placeholder/id)")
            except Exception:
                logger.warning("⚠️ Could not auto-fill username/password in standard way. Continuing.")

        # Try multiple login attempts (fill captcha + submit) to be robust
        attempts = 3
        for attempt in range(1, attempts + 1):
            logger.info(f"🔁 Login attempt {attempt}/{attempts}")
            # solve captcha from page text
            cap_val = solve_captcha_by_page_text(driver)
            filled_cap = False
            if cap_val:
                filled_cap = try_fill_captcha_inputs(driver, cap_val)
                if not filled_cap:
                    logger.info("⚠️ لم أجد حقل مناسب لكابتشا تلقائيًا بالرغم من وجود أرقام")
            else:
                logger.info("ℹ️ No captcha numbers detected on page text")

            # small wait so site registers the input
            time.sleep(0.6)

            # find and click login button (several strategies)
            clicked = False
            btn_xpaths = [
                "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'), 'login')]",
                "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'), 'submit')]",
                "//input[@type='submit']",
                "//button[contains(@id,'login') or contains(@class,'login')]",
                "//input[contains(translate(@value,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'login')]"
            ]
            for xp in btn_xpaths:
                try:
                    btns = driver.find_elements(By.XPATH, xp)
                    if btns:
                        for b in btns:
                            try:
                                b.click()
                                logger.info(f"🔘 Clicked login button via xpath: {xp}")
                                clicked = True
                                break
                            except Exception:
                                try:
                                    driver.execute_script("arguments[0].click();", b)
                                    logger.info(f"🔘 Clicked login button (JS) via xpath: {xp}")
                                    clicked = True
                                    break
                                except Exception:
                                    continue
                    if clicked:
                        break
                except Exception:
                    continue

            # fallback: press ENTER on password field
            if not clicked:
                try:
                    pass_el = driver.find_element(By.XPATH, "//input[@type='password']")
                    pass_el.send_keys(Keys.ENTER)
                    logger.info("🔘 Sent ENTER to password field as fallback submit")
                    clicked = True
                except Exception:
                    logger.warning("⚠️ Could not find button to click or send ENTER")

            # wait for a success condition (URL change or dashboard element)
            try:
                wait = WebDriverWait(driver, 8)
                success = wait.until(lambda d: self.is_logged_in())
                if success:
                    logger.info("✅ Login seems successful!")
                    return True
            except Exception:
                # not logged in yet — capture some diagnostics
                try:
                    body_text = driver.execute_script("return document.body.innerText || ''")[:800]
                except Exception:
                    body_text = "(no body text available)"
                logger.warning(f"⚠️ Login attempt {attempt} did not succeed. Page snippet:\n{body_text[:400]}")
                # small pause and try again
                time.sleep(1.2)
                # optionally re-fill username/password if page refreshed
                try:
                    u = driver.find_element(By.NAME, "username")
                    p = driver.find_element(By.NAME, "password")
                    u.clear(); u.send_keys(PANEL_USER)
                    p.clear(); p.send_keys(PANEL_PASS)
                    logger.info("✏️ Re-filled username/password after refresh")
                except Exception:
                    pass
                continue

        logger.error("❌ All login attempts failed. Check selectors, captcha, or site changes.")
        return False

    def monitor_sms(self):
        driver = self.driver
        # ensure we're logged in
        if not self.is_logged_in():
            logger.info("ℹ️ Not logged in yet — attempting login")
            self.login()
            if not self.is_logged_in():
                logger.error("❌ Could not log in — aborting monitor.")
                return

        driver.get(PANEL_SMS_URL)
        logger.info("📡 Opening SMS page and start monitoring...")
        time.sleep(4)
        while True:
            try:
                rows = driver.find_elements(By.CSS_SELECTOR, "table tbody tr")
                for row in rows:
                    try:
                        cols = row.find_elements(By.TAG_NAME, "td")
                        if len(cols) < 5:
                            continue
                        date_time = cols[0].text.strip()
                        range_text = cols[1].text.strip()
                        number = cols[2].text.strip()
                        service = cols[3].text.strip()
                        message = cols[4].text.strip()
                        if not message:
                            continue
                        uid = f"{number}_{message[:30]}"
                        if uid in self.processed:
                            continue
                        self.processed.add(uid)
                        cm = re.search(r"\b\d{4,8}\b", message)
                        code = cm.group(0) if cm else "N/A"
                        flag, display_name = country_hint_to_flag_and_name(range_text)
                        msg = (
                            "🔔 *OTP Received*\n\n"
                            f"📅 *Date:* {date_time}\n"
                            f"🌍 *Country:* {display_name} {flag}\n"
                            f"📞 *Number:* `{number}`\n"
                            f"📘 *Service:* {service}\n"
                            f"🔐 *Code:* `{code}`\n\n"
                            f"💬 *Message:*\n```\n{message}\n```"
                        )
                        send_telegram_message(msg)
                    except Exception as re_row:
                        logger.warning("⚠️ Row error: " + str(re_row))
                        continue
                time.sleep(5)
                try:
                    driver.refresh()
                except Exception:
                    driver.get(PANEL_SMS_URL)
                time.sleep(2)
            except Exception as e:
                logger.error("⚠️ Error monitoring: " + str(e))
                time.sleep(5)

    def run(self):
        self.setup_driver()
        self.login()
        self.monitor_sms()


if __name__ == "__main__":
    print("=" * 40)
    print("🚀 Starting OTP Monitor (all-in-one) - fixed login")
    print("=" * 40)
    mon = OTPMonitor(headless=False)
    mon.run()
