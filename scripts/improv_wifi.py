import sys, time, getpass, serial

port = sys.argv[1] if len(sys.argv) > 1 else "/dev/ttyACM0"
ssid = input("WiFi SSID: ")
pw = getpass.getpass("WiFi password: ")

def packet(ptype, data):
    p = b"IMPROV" + bytes([1, ptype, len(data)]) + data
    return p + bytes([sum(p) & 0xFF])

s, p = ssid.encode(), pw.encode()
body = bytes([len(s)]) + s + bytes([len(p)]) + p
rpc = bytes([0x01, len(body)]) + body + b""
rpc_pkt = packet(0x03, rpc)

ser = serial.Serial()
ser.port, ser.baudrate, ser.timeout = port, 115200, 0.5
ser.dtr = False
ser.rts = False
ser.open()
ser.write(rpc_pkt)

states = {2: "ready", 3: "provisioning", 4: "provisioned"}
buf, end = b"", time.time() + 30
while time.time() < end:
    buf += ser.read(256)
    i = buf.find(b"IMPROV")
    while i != -1 and len(buf) >= i + 9:
        ptype, ln = buf[i + 7], buf[i + 8]
        if len(buf) < i + 9 + ln + 1:
            break
        d = buf[i + 9 : i + 9 + ln]
        if ptype == 1:
            print("state:", states.get(d[0], d[0]))
            if d[0] == 4:
                pass
        elif ptype == 2:
            print("error code:", d[0])
        elif ptype == 4:
            print("result:", d)
            sys.exit(0)
        buf = buf[i + 10 + ln :]
        i = buf.find(b"IMPROV")
print("done/timeout")
