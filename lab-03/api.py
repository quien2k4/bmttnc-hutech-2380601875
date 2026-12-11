import rsa
from ecdsa.der import UnexpectedDER
from flask import Flask, jsonify, request
from werkzeug.exceptions import BadRequest, Conflict

from cipher.ecc import ECCCipher
from cipher.rsa import RSACipher

app = Flask(__name__)
rsa_cipher = RSACipher()
ecc_cipher = ECCCipher()


@app.errorhandler(BadRequest)
@app.errorhandler(Conflict)
def json_error(error):
    return jsonify({'error': error.description}), error.code


@app.errorhandler(UnicodeEncodeError)
def invalid_message(_error):
    return jsonify({'error': 'Message must be valid UTF-8 text'}), 400


def json_payload(*fields):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise BadRequest('Expected a JSON object')

    for field in fields:
        if not isinstance(data.get(field), str):
            raise BadRequest(f'{field} must be a string')

    return data


def load_rsa_keys():
    try:
        return rsa_cipher.load_keys()
    except FileNotFoundError as error:
        raise Conflict('Generate RSA keys first') from error
    except ValueError as error:
        raise Conflict('Invalid RSA keys. Generate a new key pair') from error


@app.route('/api/rsa/generate_keys', methods=['GET'])
def rsa_generate_keys():
    rsa_cipher.generate_keys()
    return jsonify({'message': 'Keys generated successfully'})


@app.route('/api/rsa/encrypt', methods=['POST'])
def rsa_encrypt():
    data = json_payload('message', 'key_type')
    if data['key_type'] != 'public':
        raise BadRequest('Invalid key type')

    _, public_key = load_rsa_keys()
    try:
        encrypted_message = rsa_cipher.encrypt(data['message'], public_key)
    except OverflowError as error:
        raise BadRequest('Message is too long for the RSA public key') from error

    return jsonify({'encrypted_message': encrypted_message.hex()})


@app.route('/api/rsa/decrypt', methods=['POST'])
def rsa_decrypt():
    data = json_payload('ciphertext', 'key_type')
    if data['key_type'] != 'private':
        raise BadRequest('Invalid key type')

    try:
        ciphertext = bytes.fromhex(data['ciphertext'])
    except ValueError as error:
        raise BadRequest('Ciphertext must be hexadecimal') from error

    private_key, _ = load_rsa_keys()
    try:
        decrypted_message = rsa_cipher.decrypt(ciphertext, private_key)
    except (rsa.DecryptionError, UnicodeDecodeError) as error:
        raise BadRequest(
            'Unable to decrypt ciphertext with the current RSA key'
        ) from error

    return jsonify({'decrypted_message': decrypted_message})


@app.route('/api/rsa/sign', methods=['POST'])
def rsa_sign_message():
    data = json_payload('message')
    private_key, _ = load_rsa_keys()
    signature = rsa_cipher.sign(data['message'], private_key)
    return jsonify({'signature': signature.hex()})


@app.route('/api/rsa/verify', methods=['POST'])
def rsa_verify_signature():
    data = json_payload('message', 'signature')
    try:
        signature = bytes.fromhex(data['signature'])
    except ValueError as error:
        raise BadRequest('Signature must be hexadecimal') from error

    _, public_key = load_rsa_keys()
    is_verified = rsa_cipher.verify(data['message'], signature, public_key)
    return jsonify({'is_verified': is_verified})


def load_ecc_keys():
    try:
        return ecc_cipher.load_keys()
    except FileNotFoundError as error:
        raise Conflict('Generate ECC keys first') from error
    except (UnexpectedDER, ValueError) as error:
        raise Conflict('Invalid ECC keys. Generate a new key pair') from error


@app.route('/api/ecc/generate_keys', methods=['GET'])
def ecc_generate_keys():
    ecc_cipher.generate_keys()
    return jsonify({'message': 'Keys generated successfully'})


@app.route('/api/ecc/sign', methods=['POST'])
def ecc_sign_message():
    data = json_payload('message')
    private_key, _ = load_ecc_keys()
    signature = ecc_cipher.sign(data['message'], private_key)
    return jsonify({'signature': signature.hex()})


@app.route('/api/ecc/verify', methods=['POST'])
def ecc_verify_signature():
    data = json_payload('message', 'signature')
    try:
        signature = bytes.fromhex(data['signature'])
    except ValueError as error:
        raise BadRequest('Signature must be hexadecimal') from error

    _, public_key = load_ecc_keys()
    is_verified = ecc_cipher.verify(data['message'], signature, public_key)
    return jsonify({'is_verified': is_verified})


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
