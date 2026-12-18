import socket
import time
from datetime import datetime

# Configuration
TARGETS = [
    ("Google DNS", "8.8.8.8", 53),
    ("Cloudflare DNS", "1.1.1.1", 53),
    ("Web HTTPS", "www.google.com", 443)
]
CHECK_INTERVAL = 5  # Seconds between checks
LOG_FILE = "network_health.log"

def check_endpoint(host, port, timeout=3):
    """Attempts a TCP connection and returns (is_up, latency_ms)."""
    start_time = time.time()
    sock = None
    try:
        sock = socket.create_connection((host, port), timeout=timeout)
        latency = (time.time() - start_time) * 1000
        return True, round(latency, 2)
    except socket.error:
        return False, None
    finally:
        if sock:
            sock.close()

def log_status(message):
    """Prints to console and appends to log file."""
    print(message)
    with open(LOG_FILE, "a") as f:
        f.write(message + "\n")

def monitor():
    print("Starting Python 2.7 network health monitor with packet loss (Ctrl+C to stop)...")
    
    # Track total attempts and failed attempts per target
    stats = {}
    for name, _, _ in TARGETS:
        stats[name] = {"sent": 0, "lost": 0}
        
    try:
        while True:
            time.sleep(CHECK_INTERVAL)
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            results = []
            for name, host, port in TARGETS:
                stats[name]["sent"] += 1
                is_up, latency = check_endpoint(host, port)
                
                if not is_up:
                    stats[name]["lost"] += 1
                
                # Calculate cumulative packet loss percentage
                loss_pct = (float(stats[name]["lost"]) / stats[name]["sent"]) * 100
                
                if is_up:
                    results.append("{0}: UP ({1}ms, {2:.1f}% loss)".format(name, latency, loss_pct))
                else:
                    results.append("{0}: DOWN ({1:.1f}% loss)".format(name, loss_pct))
            
            status_summary = " | ".join(results)
            log_line = "[{0}] {1}".format(timestamp, status_summary)
            log_status(log_line)
            
    except KeyboardInterrupt:
        print("\n--- Monitoring Stopped: Final Packet Loss Summary ---")
        for name, _, _ in TARGETS:
            sent = stats[name]["sent"]
            lost = stats[name]["lost"]
            loss_pct = (float(lost) / sent * 100) if sent > 0 else 0.0
            summary = "{0}: {1}/{2} lost ({3:.2f}% packet loss)".format(name, lost, sent, loss_pct)
            log_status(summary)

if __name__ == "__main__":
    monitor()
