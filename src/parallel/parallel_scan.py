import time
from multiprocessing import Pool, cpu_count
from src.common.scanner import scan_port


def worker(args):
    target_ip, port, abort_flag = args

    if abort_flag and abort_flag():
        return None

    if scan_port(target_ip, port):
        return port
    return None


def parallel_scan(target_ip, start_port, end_port, abort_flag=None):

    """
    Scans ports in parallel using multiprocessing.
    """
    ports = range(start_port, end_port + 1)
    tasks = [(target_ip, port, abort_flag) for port in ports]

    start_time = time.time()

    with Pool(processes=cpu_count()) as pool:
        results = pool.map(worker, tasks)

    open_ports = [port for port in results if port is not None]

    end_time = time.time()
    total_time = end_time - start_time

    return open_ports, total_time


if __name__ == "__main__":
    target = "127.0.0.1"
    start = 1
    end = 1024

    ports, duration = parallel_scan(target, start, end)

    print(f"[+] Parallel Scan Complete")
    print(f"[+] Open Ports: {ports}")
    print(f"[+] Time Taken: {duration:.2f} seconds")