import socket
import time
import threading
import subprocess
import random
import sys

HOST = "127.0.0.1"
PORT = 6379
CONTAINER_NAME = "craft_arena_app"

def connect():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(5.0)
    s.connect((HOST, PORT))
    return s

def read_line(sock):
    buf = bytearray()
    while True:
        chunk = sock.recv(1)
        if not chunk:
            break
        if chunk == b"\n":
            return buf.decode("utf-8", errors="replace").rstrip("\r")
        buf.extend(chunk)
    return buf.decode("utf-8", errors="replace").rstrip("\r")

def stage_1_basic():
    s = connect()
    s.sendall(b"SET alpha 100\n")
    assert read_line(s) == "OK"
    s.sendall(b"GET alpha\n")
    assert read_line(s) == "100"
    s.sendall(b"DEL alpha\n")
    assert read_line(s) == "OK"
    s.sendall(b"GET alpha\n")
    assert read_line(s) == "NOT_FOUND"
    s.sendall(b"UNKNOWN_CMD foo bar\n")
    assert read_line(s) == "ERROR"
    s.close()

def stage_2_tcp_framing():
    s = connect()
    s.sendall(b"SET k1 v1\nSET k2 v2\nSET k3 v3\n")
    assert read_line(s) == "OK"
    assert read_line(s) == "OK"
    assert read_line(s) == "OK"

    payload = b"SET fragmented_key fragmented_val\n"
    for b in payload:
        s.sendall(bytes([b]))
        time.sleep(0.01)
    assert read_line(s) == "OK"

    s.sendall(b"GET fragmented_key\n")
    assert read_line(s) == "fragmented_val"
    s.close()

def stage_3_slow_client():
    slow = connect()
    slow.sendall(b"SET hanging_")

    fast = connect()
    fast.sendall(b"SET fast_key alive\n")
    assert read_line(fast) == "OK"
    fast.sendall(b"GET fast_key\n")
    assert read_line(fast) == "alive"
    fast.close()

    slow.sendall(b"key done\n")
    assert read_line(slow) == "OK"
    slow.close()

def stage_4_concurrency():
    errors = []
    barrier = threading.Barrier(150)

    def worker(tid):
        try:
            s = connect()
            barrier.wait()
            for i in range(25):
                key = f"shared_{i % 10}"
                val = f"val_{tid}_{i}"
                s.sendall(f"SET {key} {val}\n".encode())
                if read_line(s) != "OK":
                    errors.append(f"SET failed on {tid}")
                s.sendall(f"GET {key}\n".encode())
                res = read_line(s)
                if res in ("", "ERROR", "NOT_FOUND"):
                    errors.append(f"Invalid GET result: {res}")
            s.close()
        except Exception as e:
            errors.append(str(e))

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(150)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert not errors, f"Concurrency failures: {errors[:5]}"

def stage_5_chaos_sigkill():
    acked_keys = {}
    stop_flag = threading.Event()

    def writer():
        try:
            s = connect()
            idx = 0
            while not stop_flag.is_set():
                k = f"persist_{idx}"
                v = f"data_{random.randint(1000, 9999)}"
                s.sendall(f"SET {k} {v}\n".encode())
                if read_line(s) == "OK":
                    acked_keys[k] = v
                idx += 1
            s.close()
        except Exception:
            pass

    t = threading.Thread(target=writer)
    t.start()
    time.sleep(1.5)

    subprocess.run(["docker", "kill", "--signal=SIGKILL", CONTAINER_NAME], check=True, stdout=subprocess.DEVNULL)
    stop_flag.set()
    t.join()

    time.sleep(0.5)
    subprocess.run(["docker", "start", CONTAINER_NAME], check=True, stdout=subprocess.DEVNULL)

    for _ in range(30):
        try:
            s = connect()
            s.close()
            break
        except Exception:
            time.sleep(0.2)
    else:
        raise RuntimeError("Server failed to restart after SIGKILL")

    s = connect()
    for k, expected_v in list(acked_keys.items()):
        s.sendall(f"GET {k}\n".encode())
        actual_v = read_line(s)
        assert actual_v == expected_v, f"Data loss on {k}: expected {expected_v}, got {actual_v}"
    s.close()

if __name__ == "__main__":
    stages = [
        ("Stage 1: Basic Protocol", stage_1_basic),
        ("Stage 2: TCP Framing", stage_2_tcp_framing),
        ("Stage 3: Slow Client Isolation", stage_3_slow_client),
        ("Stage 4: Concurrency Stress", stage_4_concurrency),
        ("Stage 5: SIGKILL Persistence", stage_5_chaos_sigkill),
    ]
    for name, fn in stages:
        try:
            fn()
            print(f"[PASS] {name}")
        except Exception as e:
            print(f"[FAIL] {name} -> {e}")
            sys.exit(1)
    print("\nALL STAGES PASSED.")
