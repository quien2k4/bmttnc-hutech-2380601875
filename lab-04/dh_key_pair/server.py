from cryptography.hazmat.primitives.asymmetric import dh
from cryptography.hazmat.primitives import serialization


# Tạo tham số Diffie-Hellman
def generate_dh_parameters():
    parameters = dh.generate_parameters(
        generator=2,
        key_size=2048
    )
    return parameters


# Tạo cặp khóa cho server
def generate_server_key_pair(parameters):
    private_key = parameters.generate_private_key()
    public_key = private_key.public_key()

    return private_key, public_key


def main():
    print("Generating DH parameters...")

    # Tạo tham số DH
    parameters = generate_dh_parameters()

    # Tạo khóa riêng tư và khóa công khai
    private_key, public_key = generate_server_key_pair(parameters)

    # Lưu khóa công khai vào file PEM
    with open("server_public_key.pem", "wb") as f:
        f.write(public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ))

    print("Server key pair generated successfully.")
    print("Public key saved to server_public_key.pem")


if __name__ == "__main__":
    main()