import socket
import ssl
import threading
from pathlib import Path


server_address = ("localhost", 12345)
clients = {}
clients_lock = threading.Lock()

cert_dir = Path(__file__).resolve().parent / "certificates"


def handle_client(client_socket, client_address):
    with clients_lock:
        clients[client_socket] = threading.Lock()

    print("Đã kết nối với:", client_address)

    try:
        with client_socket.makefile("rb") as reader:
            while True:
                data = reader.readline()

                if not data:
                    break

                message = data.decode("utf-8").rstrip("\r\n")

                if message.lower() == "exit":
                    break

                print("Nhận:", message)

                with clients_lock:
                    recipients = list(clients.items())

                for client, send_lock in recipients:
                    if client != client_socket:
                        try:
                            with send_lock:
                                client.sendall(data)
                        except OSError:
                            continue

    except (OSError, UnicodeDecodeError) as error:
        print("Lỗi:", error)

    finally:
        with clients_lock:
            clients.pop(client_socket, None)

        client_socket.close()
        print("Đã ngắt kết nối:", client_address)


def main():
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)

    context.load_cert_chain(
        certfile=cert_dir / "server-cert.crt",
        keyfile=cert_dir / "server-key.key"
    )

    server_socket = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    server_socket.bind(server_address)
    server_socket.listen(5)

    print("Server đang chờ kết nối...")

    try:
        while True:
            client_socket, client_address = server_socket.accept()

            try:
                client_socket.settimeout(10)

                ssl_socket = context.wrap_socket(
                    client_socket,
                    server_side=True
                )

                ssl_socket.settimeout(None)

                client_thread = threading.Thread(
                    target=handle_client,
                    args=(ssl_socket, client_address),
                    daemon=True
                )

                client_thread.start()

            except OSError as error:
                print("Lỗi kết nối SSL:", error)
                client_socket.close()

    except KeyboardInterrupt:
        print("\nServer đã dừng.")

    finally:
        server_socket.close()


if __name__ == "__main__":
    main()