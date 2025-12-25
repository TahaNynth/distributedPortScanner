import socket

def scan_port(target_ip: str, port: int, timeout: float = 0.5):
    """
    Attempts a TCP connection to the given IP and port.
    Returns True if port is open, False otherwise.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)

    try:
        sock.connect((target_ip, port))
        return True
    except (socket.timeout, ConnectionRefusedError, OSError):
        return False
    finally:
        sock.close()