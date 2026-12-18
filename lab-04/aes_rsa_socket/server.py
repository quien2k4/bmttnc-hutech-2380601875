from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
import socket
import threading

# Danh sách client đang kết nối
clients = {}
clients_lock = threading.Lock()


# Hàm gửi dữ liệu
def send_data(sock, data):
    length = len(data).to_bytes(4, "big")
    sock.sendall(length + data)


# Hàm nhận đủ số byte dữ liệu
def receive_exact(sock, size):
    data = bytearray()

    while len(data) < size:
        chunk = sock.recv(size - len(data))

        if not chunk:
            raise ConnectionError("Connection closed")

        data.extend(chunk)

    return bytes(data)


# Hàm nhận dữ liệu
def receive_data(sock):
    length = int.from_bytes(receive_exact(sock, 4), "big")

    if length > 1024 * 1024:
        raise ValueError("Message too large")

    return receive_exact(sock, length)


# Hàm mã hóa AES
def encrypt_message(key, message):
    cipher = AES.new(key, AES.MODE_CBC)

    ciphertext = cipher.encrypt(
        pad(message.encode("utf-8"), AES.block_size)
    )

    return cipher.iv + ciphertext


# Hàm giải mã AES
def decrypt_message(key, encrypted_message):
    iv = encrypted_message[:AES.block_size]
    ciphertext = encrypted_message[AES.block_size:]

    cipher = AES.new(key, AES.MODE_CBC, iv)

    decrypted_message = unpad(
        cipher.decrypt(ciphertext),
        AES.block_size
    )

    return decrypted_message.decode("utf-8")


# Hàm xử lý kết nối client
def handle_client(client_socket, client_address, server_key):
    print(f"Connected with {client_address}")

    try:
        # Gửi khóa công khai của server cho client
        send_data(
            client_socket,
            server_key.publickey().export_key(format="PEM")
        )

        # Nhận khóa công khai của client
        client_received_key = RSA.import_key(
            receive_data(client_socket)
        )

        # Tạo khóa AES 128 bit
        aes_key = get_random_bytes(16)

        # Mã hóa khóa AES bằng khóa công khai RSA của client
        cipher_rsa = PKCS1_OAEP.new(client_received_key)
        encrypted_aes_key = cipher_rsa.encrypt(aes_key)

        # Gửi khóa AES đã mã hóa cho client
        send_data(client_socket, encrypted_aes_key)

        # Thêm client vào danh sách
        with clients_lock:
            clients[client_socket] = (aes_key, threading.Lock())

        while True:
            # Nhận tin nhắn đã mã hóa
            encrypted_message = receive_data(client_socket)

            # Giải mã tin nhắn
            decrypted_message = decrypt_message(
                aes_key,
                encrypted_message
            )

            print(f"Received from {client_address}: {decrypted_message}")

            if decrypted_message == "exit":
                break

            # Gửi tin nhắn đến các client khác
            with clients_lock:
                recipients = list(clients.items())

            for client, (key, send_lock) in recipients:
                if client != client_socket:
                    try:
                        encrypted = encrypt_message(
                            key,
                            decrypted_message
                        )

                        with send_lock:
                            send_data(client, encrypted)

                    except OSError:
                        continue

    except (OSError, ValueError, TypeError) as error:
        print(f"Client {client_address}: {error}")

    finally:
        with clients_lock:
            clients.pop(client_socket, None)

        client_socket.close()
        print(f"Connection with {client_address} closed")


# Khởi tạo server
def main():
    server_socket = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    server_socket.bind(("localhost", 12345))
    server_socket.listen(5)

    # Tạo cặp khóa RSA 2048 bit
    server_key = RSA.generate(2048)

    print("Server is running on localhost:12345")
    print("Waiting for clients...")

    try:
        while True:
            client_socket, client_address = server_socket.accept()

            client_thread = threading.Thread(
                target=handle_client,
                args=(client_socket, client_address, server_key),
                daemon=True
            )

            client_thread.start()

    except KeyboardInterrupt:
        print("\nServer stopped.")

    finally:
        server_socket.close()


if __name__ == "__main__":
    main()