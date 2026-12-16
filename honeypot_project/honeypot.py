import socket
import datetime
import threading

HOST = '0.0.0.0'
PORT = 22222
LOG_FILE = 'honeypot_captures.log'

def log_event(message):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] {message}"
    print(log_entry) 
    with open(LOG_FILE, "a") as file:
        file.write(log_entry + "\n")

def handle_client(conn, addr):
    try:
        log_event(f"[*] New connection from {addr[0]}:{addr[1]}")
        conn.sendall(b"SSH-2.0-OpenSSH_8.9p1 Ubuntu-3ubuntu0.1\n")
        conn.sendall(b"login: ")
        username = conn.recv(1024).decode('utf-8', errors='ignore').strip()
        log_event(f"[+] Username captured from {addr[0]}: {username}")
        conn.sendall(b"Password: ")
        password = conn.recv(1024).decode('utf-8', errors='ignore').strip()
        log_event(f"[+] Password captured from {addr[0]}: {password}")
        conn.sendall(b"Permission denied, please try again.\n")
    except Exception as e:
        log_event(f"[-] Error: {e}")
    finally:
        try: conn.close()
        except: pass

def start_honeypot():
    try:
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen(5)
        log_event(f"[*] Honeypot started and listening on port {PORT}")
        while True:
            conn, addr = server.accept()
            threading.Thread(target=handle_client, args=(conn, addr)).start()
    except Exception as e:
        print(f"[!!!] CRITICAL ERROR: {e}")

if __name__ == "__main__":
    start_honeypot()
