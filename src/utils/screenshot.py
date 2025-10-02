import os
import time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urlparse


class ScreenshotCapture:
    def __init__(self, settings, use_tor=False):
        self.settings = settings
        self.use_tor = use_tor
        self.driver = None
        self.screenshot_dir = Path("storage/screenshots")
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)
    
    def _setup_driver(self):
        """Setup Firefox driver with Tor proxy if needed"""
        firefox_options = Options()
        firefox_options.add_argument("--headless")
        firefox_options.add_argument("--width=1920")
        firefox_options.add_argument("--height=1080")
        
        # Set user agent
        firefox_options.set_preference("general.useragent.override", self.settings.get("user_agent", "darkweb-scraper-starter/0.1"))
        
        if self.use_tor:
            # Configure Tor proxy
            tor_host = self.settings.get("tor", {}).get("host", "tor")
            tor_port = self.settings.get("tor", {}).get("port", 9050)
            firefox_options.set_preference("network.proxy.type", 1)
            firefox_options.set_preference("network.proxy.socks", tor_host)
            firefox_options.set_preference("network.proxy.socks_port", tor_port)
            firefox_options.set_preference("network.proxy.socks_version", 5)
        
        # Disable images for faster loading (optional)
        firefox_options.set_preference("permissions.default.image", 2)
        firefox_options.set_preference("dom.webnotifications.enabled", False)
        
        self.driver = webdriver.Firefox(options=firefox_options)
        self.driver.set_page_load_timeout(self.settings.get("http_timeout", 20))
    
    def capture_screenshot(self, url, filename=None):
        """Capture a screenshot of the given URL"""
        if not self.driver:
            self._setup_driver()
        
        try:
            # Navigate to the URL
            self.driver.get(url)
            
            # Wait for page to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Generate filename if not provided
            if not filename:
                parsed_url = urlparse(url)
                domain = parsed_url.netloc.replace(":", "_")
                path = parsed_url.path.replace("/", "_").replace(".", "_")
                if not path or path == "_":
                    path = "index"
                timestamp = int(time.time())
                filename = f"{domain}{path}_{timestamp}.png"
            
            # Ensure filename has .png extension
            if not filename.endswith('.png'):
                filename += '.png'
            
            # Take screenshot
            screenshot_path = self.screenshot_dir / filename
            self.driver.save_screenshot(str(screenshot_path))
            
            return str(screenshot_path)
            
        except Exception as e:
            print(f"Error capturing screenshot for {url}: {e}")
            return None
    
    def close(self):
        """Close the browser driver"""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
