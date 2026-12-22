import sys
from PIL import Image


def encode_image(image_path, message):
    img = Image.open(image_path).convert("RGB")
    width, height = img.size

    message_bytes = message.encode("utf-8")
    data = b"LAB5" + message_bytes + b"\x00"

    binary_message = "".join(
        format(byte, "08b") for byte in data
    )

    if len(binary_message) > width * height * 3:
        print("Thông điệp quá dài so với kích thước ảnh.")
        return

    data_index = 0

    for row in range(height):
        for col in range(width):
            pixel = list(img.getpixel((col, row)))

            for color_channel in range(3):
                if data_index < len(binary_message):
                    pixel[color_channel] = (
                        pixel[color_channel] & 254
                    ) | int(binary_message[data_index])

                    data_index += 1

            img.putpixel((col, row), tuple(pixel))

            if data_index >= len(binary_message):
                break

        if data_index >= len(binary_message):
            break

    encoded_image_path = "encoded_image.png"
    img.save(encoded_image_path)

    print("Steganography complete. Encoded image saved as",
          encoded_image_path)


def main():
    if len(sys.argv) != 3:
        print("Usage: python encrypt.py <image_path> <message>")
        return

    image_path = sys.argv[1]
    message = sys.argv[2]

    encode_image(image_path, message)


if __name__ == "__main__":
    main()