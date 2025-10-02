import time
from urllib.parse import urljoin
from bs4 import BeautifulSoup
import requests
from src.utils.screenshot import ScreenshotCapture

class Fetcher:
    def __init__(self, settings, use_tor, allowlist, capture_screenshots=False):
        self.settings = settings
        self.allow = allowlist
        self.capture_screenshots = capture_screenshots
        self.session = requests.Session()
        self.session.headers["User-Agent"] = settings.get("user_agent","darkweb-scraper-starter/0.1")
        self.proxies = {"http": None, "https": None}
        if use_tor:
            host = settings.get("tor", {}).get("host", "tor")
            port = settings.get("tor", {}).get("port", 9050)
            proxy = f"socks5h://{host}:{port}"
            self.proxies = {"http": proxy, "https": proxy}
        self.timeout = settings.get("http_timeout", 20)
        
        # Initialize screenshot capture if enabled
        self.screenshot_capture = None
        if self.capture_screenshots:
            self.screenshot_capture = ScreenshotCapture(settings, use_tor)

    def get(self, url, delay=1):
        # global & per-request politeness
        gdelay = max(delay, self.settings.get("global_delay_seconds", 2))
        time.sleep(gdelay)
        screenshot_path = None
        
        try:
            r = self.session.get(url, timeout=self.timeout, proxies=self.proxies)
            if r.status_code != 200:
                return None, [], None
            
            # Capture screenshot if enabled
            if self.capture_screenshots and self.screenshot_capture:
                screenshot_path = self.screenshot_capture.capture_screenshot(url)
            
            soup = BeautifulSoup(r.text, "html.parser")
            links = []
            for a in soup.select("a[href]"):
                href = urljoin(url, a.get("href",""))
                if self.allow.permit(href):
                    links.append(href)
            return r.text, links, screenshot_path
        except Exception:
            return None, [], None
    
    def close(self):
        """Close screenshot capture resources"""
        if self.screenshot_capture:
            self.screenshot_capture.close()
