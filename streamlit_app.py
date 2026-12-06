# =============================================================================
# 🚀 STREAMLIT ZERO-RATE ACCESS MONITOR APP - COMPLETE CODE
# =============================================================================
# To run this, you need: pip install streamlit requests pandas
# =============================================================================

import streamlit as st
import requests
import time
import pandas as pd
from typing import Dict, Any

# --- 🛑 CONFIGURATION SECTION - MANDATORY INPUTS 🛑 ---
# !!! ACTION REQUIRED: Replace placeholders with your actual tunnel details !!!
# Format: "username:password@ip_address:port"
TUNNEL_PROXY_ADDRESS = "http://YOUR_USERNAME:YOUR_PASSWORD@PROXY_IP_ADDRESS:PORT" 

# Confirmed list of Zero-Rated Endpoints provided by the user
TARGET_LIST = {
    "Scholastic_ZeroRate": "https://www.classroommagazines.scholastic.com",
    "AllInOneHomeschool": "https://www.allinonehomeschool.com",
    "Starfall": "https://www.starfall.com",
    "Abcya": "https://www.abcya.com",
    "FunBrain": "https://www.funbrain.com",
    "SplashLearn": "https://www.splashlearn.com",
    "StorylineOnline": "https://www.storylineonline.net",
    "PBSKids": "https://www.pbskids.org",
    "HighlightKids": "https://www.highlightkids.com",
    "CoolMath4Kids": "https://www.coolmath4kids.com",
    "MathGameTime": "https://www.mathgametime.com",
    "UniteForLiteracy": "https://www.uniteforliteracy.com",
    "Literactive": "https://www.literactive.com",
    "ScienceKids": "https://www.sciencekids.co.nz",
    "SwitchZoo": "https://www.switchzoo.com",
    "TurtleDiary": "https://www.turtlediary.com",
    "ElearningForKids": "https://www.e-learningforkids.org"
}
REQUEST_TIMEOUT = 25 # Time limit for each request
# ------------------------------------------------------

# =============================================================================
# 🌐 CORE CONNECTION &amp; LOGIC (The Engine)
# =============================================================================

class ZeroRateMonitor:
    """Manages connections, testing, and reporting for zero-rated endpoints."""
    def __init__(self, proxy_address: str):
        self.proxy_address = proxy_address
        self.proxy_dict = self._build_proxy_dict()

    def _build_proxy_dict(self) -&amp;gt; Dict[str, str]:
        """Constructs the dictionary format required by the requests library."""
        return {
            'http': self.proxy_address,
            'https': self.proxy_address,
        }

    def test_endpoint(self, url: str) -&amp;amp;amp;gt; Dict[str, Any]:
        """Performs a single connection test to assess health via the tunnel."""
        start_time = time.time()
        try:
            # Attempt connection using the configured proxy
            response = requests.get(url, proxies=self.proxy_dict, timeout=REQUEST_TIMEOUT)
            end_time = time.time()
            duration = end_time - start_time

            content_size = len(response.content) / (1024*1024) # Size in MB

            # Health assessment
            if response.status_code == 200:
                health_status = f"✅ LIVE (200 OK)"
            elif response.status_code &amp;gt;= 400:
                health_status = f"⚠️ HTTP_FAIL ({response.status_code})"
            elif duration &amp;gt; 20:
                health_status = f"🐢 SLOW ({duration:.2f}s)"
            else:
                health_status = "🟢 FAST"

            return {
                "Target_URL": url,
                "Status": health_status,
                "Time_Sec": f"{duration:.2f}s",
                "Size_MB": f"{content_size:.2f}MB",
                "Rate_Kbps": f"{ (content_size * 8) / duration if duration > 0 else 0:.1f} Kbps"
            }

        except requests.exceptions.ProxyError:
            return {"Target_URL": url, "Status": "❌ PROXY_ERROR (Credentials/Host Invalid)", "Time_Sec": "0.0s", "Size_MB": "0.0MB", "Rate_Kbps": "0.0 Kbps"}
        except requests.exceptions.ConnectionError:
            return {"Target_URL": url, "Status": "🌐 CONNECTION_LOST (Tunnel Down/Server Unreachable)", "Time_Sec": "0.0s", "Size_MB": "0.0MB", "Rate_Kbps": "0.0 Kbps"}
        except requests.exceptions.Timeout:
            return {"Target_URL": url, "Status": "🔴 TIMEOUT (Tunnel Hanging)", "Time_Sec": "Timeout", "Size_MB": "0.0MB", "Rate_Kbps": "0.0 Kbps"}
        except requests.exceptions.RequestException as e:
            return {"Target_URL": url, "Status": f"🔥 GENERIC_ERROR: {type(e).__name__}", "Time_Sec": "0.0s", "Size_MB": "0.0MB", "Rate_Kbps": "0.0 Kbps"}

# =============================================================================
# �