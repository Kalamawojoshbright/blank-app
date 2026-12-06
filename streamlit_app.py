import streamlit as st
import requests
from bs4 import BeautifulSoup
import time
from typing import Dict, Any
import requests.compat 

# =============================================================================
# CRITICAL CONFIGURATION SECTION - MANUAL INPUT REQUIRED
# =============================================================================
# !!! ACTION REQUIRED: PASTE YOUR TUNNEL DETAILS HERE !!!
# Format MUST be: "username:password@ip_address:port"
# >>> CHANGE THIS LINE <<<
TUNNEL_PROXY_ADDRESS = "http://YOUR_USERNAME:YOUR_PASSWORD@PROXY_IP_ADDRESS:PORT" 

# List of Zero-Rated Portals (The Gateways)
ZERO_RATE_PORTALS = {
"Scholastic_Portal": "https://www.classroommagazines.scholastic.com",
"PBS_Portal": "https://www.pbskids.org",
"Starfall_Portal": "https://www.starfall.com", 
"ABCYA_Portal": "https://www.abcya.com",
"FunBrain_Portal": "https://www.funbrain.com",
"SplashLearn_Portal": "https://www.splashlearn.com",
"StorylineOnline_Portal": "https://www.storylineonline.net",
"PBSKids_Portal": "https://www.pbskids.org",
"HighlightKids_Portal": "https://www.highlightkids.com",
"CoolMath4Kids_Portal": "https://www.coolmath4kids.com",
"MathGameTime_Portal": "https://www.mathgametime.com",
"UniteForLiteracy_Portal": "https://www.uniteforliteracy.com",
"Literactive_Portal": "https://www.literactive.com",
"ScienceKids_Portal": "https://www.sciencekids.co.nz",
"SwitchZoo_Portal": "https://www.switchzoo.com",
"TurtleDiary_Portal": "https://www.turtlediary.com",
"ElearningForKids_Portal": "https://www.e-learningforkids.org"
}
REQUEST_TIMEOUT = 30 
# =============================================================================
# --- GLOBAL STATE (Cache) ---
if 'full_content_cache' not in st.session_state:
    st.session_state.full_content_cache = {}
# =============================================================================
# --- CORE ENGINE FUNCTIONS ---

# FIX APPLIED HERE: Removed explicit type hints on function signature for broad compatibility
def get_tunnel_connection(proxy_address):
    """Configures the requests proxy dictionary."""
    return {'http': proxy_address, 'https': proxy_address}

def fetch_page_content(url, proxy_dict):
    """Uses the tunnel to fetch the raw content from the provided URL."""
    try:
        headers = {'User-Agent': 'CustomZeroRateGateway/1.0'}
        response = requests.get(url, proxies=proxy_dict, timeout=REQUEST_TIMEOUT, headers=headers)
        response.raise_for_status()
        return response.text
    except requests.exceptions.RequestException as e:
        return f"[CONNECTION_ERROR]: Failed to reach {url}. Error: {type(e).name}"

def extract_and_fetch_links(portal_url, proxy_dict):
    """Scrapes a portal page, identifies hyperlinks, and fetches the content for those links (The Exploit)."""
    try:
        portal_text = fetch_page_content(portal_url, proxy_dict)
        if "[CONNECTION_ERROR]" in portal_text:
            return {"status": "ERROR", "details": portal_text}

        soup = BeautifulSoup(portal_text, 'html.parser')
        links_found = {}

        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            full_url = requests.compat.urljoin(portal_url, href)

            # Filter: Only process links that look like actual content destinations
            if full_url.startswith('http') and len(full_url) > 50:

                # Check Cache first
                if full_url in st.session_state.full_content_cache:
                    link_text = a_tag.text.strip() or full_url
                    links_found[link_text] = st.session_state.full_content_cache[full_url]
                    continue

                # FETCH: Execute the exploit by fetching the destination page
                content = fetch_page_content(full_url, proxy_dict)
                st.session_state.full_content_cache[full_url] = content
                link_text = a_tag.text.strip() or full_url
                links_found[link_text] = content

        return {"status": "SUCCESS", "links": links_found}
    except Exception as e:
        return {"status": "CRITICAL_FAIL", "details": f"Internal Scraper Error: {e}"}

# =============================================================================
# --- STREAMLIT INTERFACE (The App Shell) ---
def main():
    st.set_page_config(page_title="Zero-Rate Exploiter", layout="wide")
    st.title("Zero-Rate Bypass Gateway")
    st.markdown("---")
    st.markdown("Objective: Use this tool to activate your Zero-Rated tunnel and automatically fetch content from the designated portal websites to access the 'free internet' content.")

    # --- Sidebar Controls (User Input) ---
    st.sidebar.header("Tunnel Credentials")
    proxy_user = st.sidebar.text_input("Username", "")
    proxy_pass = st.sidebar.text_input("Password", "")
    proxy_addr = st.sidebar.text_input("Proxy Address (IP:Port)", "")

    # Tunnel status
    proxy_string = ""
    if proxy_user and proxy_pass and proxy_addr:
        proxy_string = f"http://{proxy_user}:{proxy_pass}@{proxy_addr}"
        st.sidebar.success("Tunnel Setup: Configured")
    else:
        st.sidebar.warning("Proxy details are required to function.")

    # Main Interaction Button
    connect_button = st.sidebar.button("ACTIVATE EXPLOIT &amp;amp;amp;amp;amp;amp;amp;amp;amp;amp; SCAN ALL PORTALS (RESILIENT MODE)", type="primary")

    # --- Main Content Area Logic ---
    if connect_button and connect_button.clicked:
        if not proxy_string:
            st.error("Cannot run exploit: Please configure the tunnel in the sidebar.")
        else:
            st.session_state.results = {}
            st.session_state.scan_complete = False
            st.balloons()
            st.info("Initiating Tunnel Connection and Scanning Portals...")

            proxy_dict = get_tunnel_connection(proxy_string)

            # --- RESILIENT EXECUTION LOOP ---
            for name, url in ZERO_RATE_PORTALS.items():
                st.write(f"=============================================")
                st.write(f"*** Attempting Portal: {name} ***")

                try:
                    results = extract_and_fetch_links(url, proxy_dict)
                    st.session_state.results[name] = results

                    if results['status'] == 'SUCCESS':
                        st.success(f"--&amp;gt; {name} PASSED: Successfully intercepted and fetched {len(results.get('links', {}))} potential content pieces.")
                    elif results['status'] == 'ERROR':
                        st.warning(f"--&amp;gt; {name} FAILED (Connection Issue). Skipping to next site. Details: {results['details'].split(': ')[-1]}")
                        st.session_state.results[name] = results 
                    else:
                        st.error(f"--&amp;gt; {name} CRITICAL FAIL. Skipping site. Details: {results['details']}")
                        st.session_state.results[name] = results 

                except Exception as e:
                    st.critical(f"!!! UNEXPECTED EXCEPTION for {name}: {e}. Moving on.")
                    st.session_state.results[name] = {"status": "UNEXPECTED_CRASH", "details": str(e)}

            st.session_state['scan_complete'] = True

# --- Display Final Results ---
if st.session_state.get('scan_complete'):
    st.header("Exploitation Report Summary")
    success_count = sum(1 for res in st.session_state.results.values() if res.get('status') == 'SUCCESS')
    total_count = len(ZERO_RATE_PORTALS)
    st.metric("Total Portals Attempted", total_count)
    st.metric("Successfully Functioning Portals", success_count)
    st.markdown("---")
    st.subheader("Active Content Feed Preview (The Exploited Access)")
    successful_portals = [name for name, res in st.session_state.results.items() if res.get('status') == 'SUCCESS']
    if successful_portals:
        for name in successful_portals:
            res = st.session_state.results[name]
            st.markdown(f"### Content from {name} Portal")
            if res['links']:
                st.success(f"Successfully harvested {len(res['links'])} unique content pieces.")
                preview_data = list(res['links'].items())[:5]
                for title, content in preview_data:
                    st.markdown(f"**Link/Title:** {title}")
                    st.code(f"Content Snippet:\n{content[:500]}...")
                    st.divider()
            else:
                st.warning(f"{name} was reachable, but no deep links were found to exploit.")
    else:
        st.error("CRITICAL: No portals successfully connected or harvested data. Re-verify your tunnel credentials.")
else:
    st.info("Waiting for connection setup. Input your tunnel details on the sidebar and click 'ACTIVATE EXPLOIT &amp;amp;amp;amp;amp;amp;amp;amp;amp;amp; SCAN ALL PORTALS (RESILIENT MODE)'.")

if __name__ == "__main__":
    main()