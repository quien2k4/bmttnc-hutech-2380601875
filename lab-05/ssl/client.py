import socket
import ssl
import threading
from pathlib import Path


server_address = ("localhost", 12345)

cert_dir = Path(__file__).resolve().parent / "certificates"


def receive_data(ssl_socket):
    try:
        with ssl_socket.makefile("rb") as reader:
            while True:
                data = reader.readline()

                if not data:
                    break

                print("\nNhận:", data.decode("utf-8").rstrip("\r\n"))

    except (OSError, UnicodeDecodeError):
        pass

    finally:
        print("\nKết nối đã đóng.")


def main():
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)

    context.load_verify_locations(
        cafile=cert_dir / "server-cert.crt"
    )

    try:
        with socket.create_connection(server_address) as client_socket:
            with context.wrap_socket(
                client_socket,
                server_hostname="localhost"
            ) as ssl_socket:

                print("Đã kết nối đến server.")
                print("Phiên bản SSL/TLS:", ssl_socket.version())

                receive_thread = threading.Thread(
                    target=receive_data,
                    args=(ssl_socket,),
                    daemon=True
                )

                receive_thread.start()

                while True:
                    message = input("Nhập tin nhắn: ")

                    ssl_socket.sendall(
                        (message + "\n").encode("utf-8")
                    )

                    if message.lower() == "exit":
                        break

    except ConnectionRefusedError:
        print("Không thể kết nối. Vui lòng chạy server trước.")

    except ssl.SSLError as error:
        print("Lỗi SSL:", error)

    except OSError as error:
        print("Lỗi kết nối:", error)

    except KeyboardInterrupt:
        print("\nĐã thoát chương trình.")


if __name__ == "__main__":
    main()