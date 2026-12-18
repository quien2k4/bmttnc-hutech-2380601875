from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Util.Padding import pad, unpad
import socket
import threading


def send_data(sock, data):
    length = len(data).to_bytes(4, "big")
    sock.sendall(length + data)


def receive_exact(sock, size):
    data = bytearray()

    while len(data) < size:
        chunk = sock.recv(size - len(data))

        if not chunk:
            raise ConnectionError("Connection closed")

        data.extend(chunk)

    return bytes(data)


def receive_data(sock):
    length = int.from_bytes(receive_exact(sock, 4), "big")

    if length > 1024 * 1024:
        raise ValueError("Message too large")

    return receive_exact(sock, length)


def encrypt_message(key, message):
    cipher = AES.new(key, AES.MODE_CBC)

    ciphertext = cipher.encrypt(
        pad(message.encode("utf-8"), AES.block_size)
    )

    return cipher.iv + ciphertext


def decrypt_message(key, encrypted_message):
    iv = encrypted_message[:AES.block_size]
    ciphertext = encrypted_message[AES.block_size:]

    cipher = AES.new(key, AES.MODE_CBC, iv)

    decrypted_message = unpad(
        cipher.decrypt(ciphertext),
        AES.block_size
    )

    return decrypted_message.decode("utf-8")


def receive_messages(client_socket, aes_key):
    try:
        while True:
            encrypted_message = receive_data(client_socket)

            decrypted_message = decrypt_message(
                aes_key,
                encrypted_message
            )

            print(f"\nReceived: {decrypted_message}")

    except (OSError, ValueError):
        print("\nDisconnected from server.")


def main():
    client_socket = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    try:
        client_socket.connect(("localhost", 12345))

        print("Connected to server.")

        client_key = RSA.generate(2048)

        server_public_key = RSA.import_key(
            receive_data(client_socket)
        )

        send_data(
            client_socket,
            client_key.publickey().export_key(format="PEM")
        )

        encrypted_aes_key = receive_data(client_socket)

        cipher_rsa = PKCS1_OAEP.new(client_key)
        aes_key = cipher_rsa.decrypt(encrypted_aes_key)

        print("AES key received successfully.")

        receive_thread = threading.Thread(
            target=receive_messages,
            args=(client_socket, aes_key),
            daemon=True
        )

        receive_thread.start()

        while True:
            message = input("Enter message ('exit' to quit): ")

            encrypted_message = encrypt_message(
                aes_key,
                message
            )

            send_data(client_socket, encrypted_message)

            if message == "exit":
                break

    except ConnectionRefusedError:
        print("Cannot connect to server. Please start server.py first.")

    except (OSError, ValueError, TypeError) as error:
        print(f"Error: {error}")

    except KeyboardInterrupt:
        print("\nClient stopped.")

    finally:
        client_socket.close()


if __name__ == "__main__":
    main()