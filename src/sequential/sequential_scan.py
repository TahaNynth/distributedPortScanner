import time
from src.common.scanner import scan_port


def sequential_scan(target_ip, start_port, end_port, abort_flag=None):
    """
    Scans ports sequentially (single-threaded).
    Returns list of open ports and total time taken.
    """
    open_ports = []
    start_time = time.time()

    for port in range(start_port, end_port + 1):
        if abort_flag and abort_flag():
            break

        if scan_port(target_ip, port):
            open_ports.append(port)

    end_time = time.time()
    total_time = end_time - start_time

    return open_ports, total_time


if __name__ == "__main__":
    target = "127.0.0.1"
    start = 1
    end = 1024

    ports, duration = sequential_scan(target, start, end)

    print(f"[+] Sequential Scan Complete")
    print(f"[+] Open Ports: {ports}")
    print(f"[+] Time Taken: {duration:.2f} seconds")
