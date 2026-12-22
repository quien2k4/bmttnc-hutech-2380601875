import sys
from PIL import Image


def decode_image(encoded_image_path):
    img = Image.open(encoded_image_path).convert("RGB")
    width, height = img.size

    binary_message = ""
    message_bytes = bytearray()

    for row in range(height):
        for col in range(width):
            pixel = img.getpixel((col, row))

            for color_channel in range(3):
                binary_message += str(pixel[color_channel] & 1)

                if len(binary_message) == 8:
                    byte = int(binary_message, 2)
                    binary_message = ""

                    if byte == 0:
                        if not message_bytes.startswith(b"LAB5"):
                            return None

                        try:
                            return message_bytes[4:].decode("utf-8")
                        except UnicodeDecodeError:
                            return None

                    message_bytes.append(byte)

                    if len(message_bytes) == 4:
                        if message_bytes != b"LAB5":
                            return None

    return None


def main():
    if len(sys.argv) != 2:
        print("Usage: python decrypt.py <encoded_image_path>")
        return

    encoded_image_path = sys.argv[1]
    decoded_message = decode_image(encoded_image_path)

    if decoded_message is None:
        print("Không tìm thấy thông điệp ẩn.")
    else:
        print("Decoded message:", decoded_message)


if __name__ == "__main__":
    main()