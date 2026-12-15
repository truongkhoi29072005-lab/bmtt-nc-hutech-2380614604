from flask import Flask, jsonify, request

from cipher.caesar import CaesarCipher
from cipher.ecc import ECCCipher
from cipher.playfair import PlayFairCipher
from cipher.railfence import RailFenceCipher
from cipher.rsa import RSACipher
from cipher.transposition import TranspositionCipher
from cipher.vigenere import VigenereCipher

app = Flask(__name__)

# Cipher instances
caesar_cipher = CaesarCipher()
vigenere_cipher = VigenereCipher()
railfence_cipher = RailFenceCipher()
playfair_cipher = PlayFairCipher()
transposition_cipher = TranspositionCipher()
rsa_cipher = RSACipher()
ecc_cipher = ECCCipher()


def _get_json_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, (jsonify({"error": "Invalid or missing JSON request body."}), 400)
    return data, None


def _parse_int(value, field_name: str):
    if isinstance(value, bool):
        raise ValueError(f"Field '{field_name}' must be an integer.")
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Field '{field_name}' must be an integer.") from exc


# ==================== CAESAR CIPHER ====================
@app.route("/api/caesar/encrypt", methods=["POST"])
def caesar_encrypt():
    data, err = _get_json_body()
    if err:
        return err
    if "plain_text" not in data or "key" not in data:
        return jsonify({"error": "Fields 'plain_text' and 'key' are required."}), 400
    try:
        plain_text = str(data["plain_text"])
        key = _parse_int(data["key"], "key")
        encrypted_text = caesar_cipher.encrypt_text(plain_text, key)
        return jsonify({"encrypted_message": encrypted_text})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/api/caesar/decrypt", methods=["POST"])
def caesar_decrypt():
    data, err = _get_json_body()
    if err:
        return err
    if "cipher_text" not in data or "key" not in data:
        return jsonify({"error": "Fields 'cipher_text' and 'key' are required."}), 400
    try:
        cipher_text = str(data["cipher_text"])
        key = _parse_int(data["key"], "key")
        decrypted_text = caesar_cipher.decrypt_text(cipher_text, key)
        return jsonify({"decrypted_message": decrypted_text})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


# ==================== VIGENERE CIPHER ====================
@app.route("/api/vigenere/encrypt", methods=["POST"])
def vigenere_encrypt():
    data, err = _get_json_body()
    if err:
        return err
    if "plain_text" not in data or "key" not in data:
        return jsonify({"error": "Fields 'plain_text' and 'key' are required."}), 400
    try:
        plain_text = str(data["plain_text"])
        key = str(data["key"])
        encrypted_text = vigenere_cipher.vigenere_encrypt(plain_text, key)
        return jsonify({"encrypted_text": encrypted_text})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/api/vigenere/decrypt", methods=["POST"])
def vigenere_decrypt():
    data, err = _get_json_body()
    if err:
        return err
    if "cipher_text" not in data or "key" not in data:
        return jsonify({"error": "Fields 'cipher_text' and 'key' are required."}), 400
    try:
        cipher_text = str(data["cipher_text"])
        key = str(data["key"])
        decrypted_text = vigenere_cipher.vigenere_decrypt(cipher_text, key)
        return jsonify({"decrypted_text": decrypted_text})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


# ==================== RAIL FENCE CIPHER ====================
@app.route("/api/railfence/encrypt", methods=["POST"])
def railfence_encrypt():
    data, err = _get_json_body()
    if err:
        return err
    if "plain_text" not in data or "key" not in data:
        return jsonify({"error": "Fields 'plain_text' and 'key' are required."}), 400
    try:
        plain_text = str(data["plain_text"])
        key = _parse_int(data["key"], "key")
        encrypted_text = railfence_cipher.rail_fence_encrypt(plain_text, key)
        return jsonify({"encrypted_text": encrypted_text})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/api/railfence/decrypt", methods=["POST"])
def railfence_decrypt():
    data, err = _get_json_body()
    if err:
        return err
    if "cipher_text" not in data or "key" not in data:
        return jsonify({"error": "Fields 'cipher_text' and 'key' are required."}), 400
    try:
        cipher_text = str(data["cipher_text"])
        key = _parse_int(data["key"], "key")
        decrypted_text = railfence_cipher.rail_fence_decrypt(cipher_text, key)
        return jsonify({"decrypted_text": decrypted_text})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


# ==================== PLAYFAIR CIPHER ====================
@app.route("/api/playfair/creatematrix", methods=["POST"])
def playfair_creatematrix():
    data, err = _get_json_body()
    if err:
        return err
    if "key" not in data:
        return jsonify({"error": "Field 'key' is required."}), 400
    key = str(data["key"])
    playfair_matrix = playfair_cipher.create_playfair_matrix(key)
    return jsonify({"playfair_matrix": playfair_matrix})


@app.route("/api/playfair/encrypt", methods=["POST"])
def playfair_encrypt():
    data, err = _get_json_body()
    if err:
        return err
    if "plain_text" not in data or "key" not in data:
        return jsonify({"error": "Fields 'plain_text' and 'key' are required."}), 400
    try:
        plain_text = str(data["plain_text"])
        key = str(data["key"])
        playfair_matrix = playfair_cipher.create_playfair_matrix(key)
        encrypted_text = playfair_cipher.playfair_encrypt(plain_text, playfair_matrix)
        return jsonify({"encrypted_text": encrypted_text})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/api/playfair/decrypt", methods=["POST"])
def playfair_decrypt():
    data, err = _get_json_body()
    if err:
        return err
    if "cipher_text" not in data or "key" not in data:
        return jsonify({"error": "Fields 'cipher_text' and 'key' are required."}), 400
    try:
        cipher_text = str(data["cipher_text"])
        key = str(data["key"])
        playfair_matrix = playfair_cipher.create_playfair_matrix(key)
        decrypted_text = playfair_cipher.playfair_decrypt(cipher_text, playfair_matrix)
        return jsonify({"decrypted_text": decrypted_text})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


# ==================== TRANSPOSITION CIPHER ====================
@app.route("/api/transposition/encrypt", methods=["POST"])
def transposition_encrypt():
    data, err = _get_json_body()
    if err:
        return err
    if "plain_text" not in data or "key" not in data:
        return jsonify({"error": "Fields 'plain_text' and 'key' are required."}), 400
    try:
        plain_text = str(data["plain_text"])
        key = _parse_int(data["key"], "key")
        encrypted_text = transposition_cipher.encrypt(plain_text, key)
        return jsonify({"encrypted_text": encrypted_text})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/api/transposition/decrypt", methods=["POST"])
def transposition_decrypt():
    data, err = _get_json_body()
    if err:
        return err
    if "cipher_text" not in data or "key" not in data:
        return jsonify({"error": "Fields 'cipher_text' and 'key' are required."}), 400
    try:
        cipher_text = str(data["cipher_text"])
        key = _parse_int(data["key"], "key")
        decrypted_text = transposition_cipher.decrypt(cipher_text, key)
        return jsonify({"decrypted_text": decrypted_text})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


# ==================== RSA CIPHER ALGORITHM ====================
@app.route("/api/rsa/generate_keys", methods=["GET"])
def rsa_generate_keys():
    rsa_cipher.generate_keys()
    return jsonify({"message": "Keys generated successfully"})


@app.route("/api/rsa/encrypt", methods=["POST"])
def rsa_encrypt():
    data, err = _get_json_body()
    if err:
        return err
    if "message" not in data or "key_type" not in data:
        return jsonify({"error": "Fields 'message' and 'key_type' are required."}), 400

    message = str(data["message"])
    key_type = data["key_type"]
    try:
        private_key, public_key = rsa_cipher.load_keys()
    except FileNotFoundError:
        return jsonify({"error": "RSA keys not found. Please generate keys first."}), 400

    if key_type == "public":
        key = public_key
    elif key_type == "private":
        key = private_key
    else:
        return jsonify({"error": "Invalid key type"}), 400

    try:
        encrypted_message = rsa_cipher.encrypt(message, key)
    except (OverflowError, ValueError) as exc:
        return jsonify({"error": str(exc)}), 400

    encrypted_hex = encrypted_message.hex()
    return jsonify({"encrypted_message": encrypted_hex})


@app.route("/api/rsa/decrypt", methods=["POST"])
def rsa_decrypt():
    data, err = _get_json_body()
    if err:
        return err
    if "ciphertext" not in data or "key_type" not in data:
        return jsonify({"error": "Fields 'ciphertext' and 'key_type' are required."}), 400

    ciphertext_hex = str(data["ciphertext"]).strip()
    key_type = data["key_type"]
    try:
        private_key, public_key = rsa_cipher.load_keys()
    except FileNotFoundError:
        return jsonify({"error": "RSA keys not found. Please generate keys first."}), 400

    if key_type == "public":
        key = public_key
    elif key_type == "private":
        key = private_key
    else:
        return jsonify({"error": "Invalid key type"}), 400

    try:
        ciphertext = bytes.fromhex(ciphertext_hex)
    except ValueError:
        return jsonify({"error": "Invalid hex ciphertext."}), 400

    decrypted_message = rsa_cipher.decrypt(ciphertext, key)
    if decrypted_message is False:
        return jsonify({"error": "Decryption failed."}), 400
    return jsonify({"decrypted_message": decrypted_message})


@app.route("/api/rsa/sign", methods=["POST"])
def rsa_sign_message():
    data, err = _get_json_body()
    if err:
        return err
    if "message" not in data:
        return jsonify({"error": "Field 'message' is required."}), 400

    message = str(data["message"])
    try:
        private_key, _ = rsa_cipher.load_keys()
    except FileNotFoundError:
        return jsonify({"error": "RSA keys not found. Please generate keys first."}), 400

    signature = rsa_cipher.sign(message, private_key)
    signature_hex = signature.hex()
    return jsonify({"signature": signature_hex})


@app.route("/api/rsa/verify", methods=["POST"])
def rsa_verify_signature():
    data, err = _get_json_body()
    if err:
        return err
    if "message" not in data or "signature" not in data:
        return jsonify({"error": "Fields 'message' and 'signature' are required."}), 400

    message = str(data["message"])
    signature_hex = str(data["signature"]).strip()
    try:
        _, public_key = rsa_cipher.load_keys()
    except FileNotFoundError:
        return jsonify({"error": "RSA keys not found. Please generate keys first."}), 400

    try:
        signature = bytes.fromhex(signature_hex)
    except ValueError:
        return jsonify({"is_verified": False})

    is_verified = rsa_cipher.verify(message, signature, public_key)
    return jsonify({"is_verified": is_verified})


# ==================== ECC CIPHER ALGORITHM ====================
@app.route("/api/ecc/generate_keys", methods=["GET"])
def ecc_generate_keys():
    ecc_cipher.generate_keys()
    return jsonify({"message": "Keys generated successfully"})


@app.route("/api/ecc/sign", methods=["POST"])
def ecc_sign_message():
    data, err = _get_json_body()
    if err:
        return err
    if "message" not in data:
        return jsonify({"error": "Field 'message' is required."}), 400

    message = str(data["message"])
    try:
        private_key, _ = ecc_cipher.load_keys()
    except FileNotFoundError:
        return jsonify({"error": "ECC keys not found. Please generate keys first."}), 400

    signature = ecc_cipher.sign(message, private_key)
    signature_hex = signature.hex()
    return jsonify({"signature": signature_hex})


@app.route("/api/ecc/verify", methods=["POST"])
def ecc_verify_signature():
    data, err = _get_json_body()
    if err:
        return err
    if "message" not in data or "signature" not in data:
        return jsonify({"error": "Fields 'message' and 'signature' are required."}), 400

    message = str(data["message"])
    signature_hex = str(data["signature"]).strip()
    try:
        _, public_key = ecc_cipher.load_keys()
    except FileNotFoundError:
        return jsonify({"error": "ECC keys not found. Please generate keys first."}), 400

    try:
        signature = bytes.fromhex(signature_hex)
    except ValueError:
        return jsonify({"is_verified": False})

    is_verified = ecc_cipher.verify(message, signature, public_key)
    return jsonify({"is_verified": is_verified})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
