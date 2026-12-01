import socket
import struct

TARGET_PORT = 3520

sniffer = socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.ntohs(0x0003))
print("Capturing live traffic on port {}... Press Ctrl+C to stop.".format(TARGET_PORT))

try:
    while True:
        raw_data, addr = sniffer.recvfrom(65535)
        
        # Unpack Ethernet header (14 bytes)
        dest_mac, src_mac, eth_proto = struct.unpack('!6s6sH', raw_data[:14])
        
        # Check for IPv4 (0x0800)
        if eth_proto == 0x0800:
            ip_header = raw_data[14:34]
            iph = struct.unpack('!BBHHHBBH4s4s', ip_header)
            
            ihl = (iph[0] & 0xF) * 4
            protocol = iph[6]
            src_ip = socket.inet_ntoa(iph[8])
            dst_ip = socket.inet_ntoa(iph[9])
            
            transport_offset = 14 + ihl

            # TCP (Protocol 6)
            if protocol == 6 and len(raw_data) >= transport_offset + 20:
                tcp_header = struct.unpack('!HHLLBBHHH', raw_data[transport_offset:transport_offset + 20])
                src_port, dst_port = tcp_header[0], tcp_header[1]
                tcp_header_len = (tcp_header[4] >> 4) * 4
                payload = raw_data[transport_offset + tcp_header_len:]

                if src_port == TARGET_PORT or dst_port == TARGET_PORT:
                    if payload:  # Remove this 'if' if you also want empty SYN/ACK packets
                        print("[TCP] {}:{} -> {}:{} | Data: {}".format(
                            src_ip, src_port, dst_ip, dst_port, repr(payload)
                        ))

            # UDP (Protocol 17)
            elif protocol == 17 and len(raw_data) >= transport_offset + 8:
                udp_header = struct.unpack('!HHHH', raw_data[transport_offset:transport_offset + 8])
                src_port, dst_port = udp_header[0], udp_header[1]
                payload = raw_data[transport_offset + 8:]

                if src_port == TARGET_PORT or dst_port == TARGET_PORT:
                    print("[UDP] {}:{} -> {}:{} | Data: {}".format(
                        src_ip, src_port, dst_ip, dst_port, repr(payload)
                    ))

except KeyboardInterrupt:
    print("\nStopped.")
