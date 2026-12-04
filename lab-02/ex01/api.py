from flask import Flask, request, jsonify
from cipher.caesar import CaesarCipher
app = Flask(__name__)

Caesar_cipher = CaesarCipher()

@app.route("/api/caesar/encrypt", methods = ["POST"])
def caesar_encrypt():
    data = request.json
    plain_text = data['plain_text']
    key = int(data['key'])
    encryted_text = Caesar_cipher.encrypt_text(plain_text, key)
    return jsonify({'encryteb_message' : encryted_text})
@app.route("/api/caesar/decrypt", methods=["POST"])
def caesar_decrypt():
    data = request.json
    cipher_text = data['cipher_text']
    key = int(data['key'])
    decryted_text = Caesar_cipher.decrypt_text(cipher_text, key)
    return jsonify({'dencryteb_message' : decryted_text})

#main function

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)