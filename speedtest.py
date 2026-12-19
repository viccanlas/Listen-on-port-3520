import urllib2
import json
import time
import datetime

def pure_python_speedtest():
    # Build the exact hostname cleanly so copy-pasting never strips the subdomain
    speed_host = ".".join(["speed", "cloudflare", "com"])
    base_url = "https://" + speed_host
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": base_url + "/"
    }
    
    isp_url = "http://" + ".".join(["ip-api", "com"]) + "/json"
    trace_url = base_url + "/cdn-cgi/trace"
    ping_url = base_url + "/__down?bytes=0"
    download_url = base_url + "/__down?bytes=25000000"  # 25 MB
    upload_url = base_url + "/__up"
    
    # Capture current local date and time
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")
    
    # 0A. Fetch ISP and Client IP/City
    isp = "Unknown ISP"
    client_ip = "Unknown IP"
    client_city = "Unknown City"
    try:
        isp_req = urllib2.Request(isp_url, headers=headers)
        isp_res = urllib2.urlopen(isp_req, timeout=10)
        isp_data = json.loads(isp_res.read())
        isp_res.close()
        
        isp = isp_data.get("isp", "Unknown ISP")
        client_ip = isp_data.get("query", "Unknown IP")
        client_city = isp_data.get("city", "Unknown City")
    except Exception as e:
        isp = "Lookup failed ({0})".format(e)
    
    # 0B. Fetch Cloudflare Edge Server Airport Code (colo)
    server_colo = "Unknown Server"
    try:
        trace_req = urllib2.Request(trace_url, headers=headers)
        trace_res = urllib2.urlopen(trace_req, timeout=10)
        trace_text = trace_res.read()
        trace_res.close()
        
        for line in trace_text.splitlines():
            if line.startswith("colo="):
                server_colo = line.split("=")[1].strip()
                break
    except Exception:
        pass
            
    print("Date & Time: {0}".format(timestamp))
    print("ISP: {0} ({1} - {2})".format(isp, client_ip, client_city))
    print("Test Server: {0} ({1})".format(speed_host, server_colo))
    print("-" * 50)
    
    # 1. Measure latency (Ping)
    ping_start = time.time()
    ping_req = urllib2.Request(ping_url, headers=headers)
    ping_res = urllib2.urlopen(ping_req, timeout=15)
    ping_res.read()
    ping_res.close()
    ping_ms = (time.time() - ping_start) * 1000.0
    
    # 2. Measure Download Speed (25 MB)
    dl_start = time.time()
    dl_req = urllib2.Request(download_url, headers=headers)
    dl_res = urllib2.urlopen(dl_req, timeout=30)
    dl_data = dl_res.read()
    dl_res.close()
    dl_duration = time.time() - dl_start
    
    dl_megabits = (len(dl_data) * 8) / 1000000.0
    download_mbps = dl_megabits / dl_duration
    
    # 3. Measure Upload Speed (10 MB POST payload)
    upload_bytes = 10000000  # 10 MB
    upload_payload = b"0" * upload_bytes
    
    ul_headers = headers.copy()
    ul_headers["Content-Type"] = "application/octet-stream"
    
    ul_start = time.time()
    ul_req = urllib2.Request(upload_url, data=upload_payload, headers=ul_headers)
    ul_res = urllib2.urlopen(ul_req, timeout=30)
    ul_res.read()
    ul_res.close()
    ul_duration = time.time() - ul_start
    
    ul_megabits = (upload_bytes * 8) / 1000000.0
    upload_mbps = ul_megabits / ul_duration
    
    print("Ping: {0:.2f} ms".format(ping_ms))
    print("Download: {0:.2f} Mbps".format(download_mbps))
    print("Upload: {0:.2f} Mbps".format(upload_mbps))

if __name__ == "__main__":
    pure_python_speedtest()
