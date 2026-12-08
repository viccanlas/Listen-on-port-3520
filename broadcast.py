import socket
import datetime

INTERFACE = "eth0"
PORT = 3520
BROADCAST_IP = "255.255.255.255"

SO_BINDTODEVICE = getattr(socket, "SO_BINDTODEVICE", 25)

def build_callerid_payload(line="01", number="555-0199", name="JANE DOE"):
    now = datetime.datetime.now()
    date_str = now.strftime("%m/%d")
    time_str = now.strftime("%I:%M %p")
    
    header = "^^<U>000001<S>00000$"
    data = "{0:<2} I S 0000 G A2 {1} {2} {3:<14} {4:<15}".format(
        line, date_str, time_str, number, name
    )
    
    return (header + data).encode("ascii")

def broadcast_caller_id(payload):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.setsockopt(socket.SOL_SOCKET, SO_BINDTODEVICE, INTERFACE.encode("utf-8"))
        
        # Removed sock.bind(("", PORT)) to avoid port 3520 conflict
        sock.sendto(payload, (BROADCAST_IP, PORT))
        print("Broadcasted on {0} ({1}:{2}):\n{3}".format(
            INTERFACE, BROADCAST_IP, PORT, payload.decode("ascii")
        ))
    finally:
        sock.close()

if __name__ == "__main__":
    message = build_callerid_payload(
        line="01", 
        number="770-555-1234", 
        name="JOHN SMITH"
    )
    broadcast_caller_id(message)
