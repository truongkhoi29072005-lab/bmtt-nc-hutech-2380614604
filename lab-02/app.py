from flask import Flask, render_template, request

from cipher.caesar import CaesarCipher
from cipher.playfair import PlayFairCipher
from cipher.railfence import RailFenceCipher
from cipher.transposition import TranspositionCipher
from cipher.vigenere import VigenereCipher

app = Flask(__name__)


# ==================== HOME ====================
@app.route("/")
def home():
    return render_template("index.html")


# ==================== CAESAR CIPHER (BÀI 06) ====================
@app.route("/caesar")
def caesar():
    return render_template("caesar.html")


@app.route("/encrypt", methods=["POST"])
def caesar_encrypt():
    text = request.form.get("inputPlainText", "")
    key_raw = request.form.get("inputKeyPlain", "")
    try:
        key = int(key_raw)
        caesar_cipher = CaesarCipher()
        encrypted_text = caesar_cipher.encrypt_text(text, key)
        return render_template(
            "caesar.html",
            plain_text=text,
            key_plain=key_raw,
            encrypted_text=encrypted_text,
        )
    except ValueError:
        return render_template(
            "caesar.html",
            plain_text=text,
            key_plain=key_raw,
            error_encrypt="Key phải là một số nguyên hợp lệ.",
        ), 400


@app.route("/decrypt", methods=["POST"])
def caesar_decrypt():
    text = request.form.get("inputCipherText", "")
    key_raw = request.form.get("inputKeyCipher", "")
    try:
        key = int(key_raw)
        caesar_cipher = CaesarCipher()
        decrypted_text = caesar_cipher.decrypt_text(text, key)
        return render_template(
            "caesar.html",
            cipher_text=text,
            key_cipher=key_raw,
            decrypted_text=decrypted_text,
        )
    except ValueError:
        return render_template(
            "caesar.html",
            cipher_text=text,
            key_cipher=key_raw,
            error_decrypt="Key phải là một số nguyên hợp lệ.",
        ), 400


# ==================== VIGENERE CIPHER ====================
@app.route("/vigenere")
def vigenere():
    return render_template("vigenere.html")


@app.route("/vigenere/encrypt", methods=["POST"])
def vigenere_encrypt():
    text = request.form.get("inputPlainText", "")
    key = request.form.get("inputKeyPlain", "")
    try:
        cipher = VigenereCipher()
        encrypted_text = cipher.vigenere_encrypt(text, key)
        return render_template(
            "vigenere.html",
            plain_text=text,
            key_plain=key,
            encrypted_text=encrypted_text,
        )
    except ValueError as exc:
        return render_template(
            "vigenere.html",
            plain_text=text,
            key_plain=key,
            error_encrypt=str(exc),
        ), 400


@app.route("/vigenere/decrypt", methods=["POST"])
def vigenere_decrypt():
    text = request.form.get("inputCipherText", "")
    key = request.form.get("inputKeyCipher", "")
    try:
        cipher = VigenereCipher()
        decrypted_text = cipher.vigenere_decrypt(text, key)
        return render_template(
            "vigenere.html",
            cipher_text=text,
            key_cipher=key,
            decrypted_text=decrypted_text,
        )
    except ValueError as exc:
        return render_template(
            "vigenere.html",
            cipher_text=text,
            key_cipher=key,
            error_decrypt=str(exc),
        ), 400


# ==================== RAIL FENCE CIPHER ====================
@app.route("/railfence")
def railfence():
    return render_template("railfence.html")


@app.route("/railfence/encrypt", methods=["POST"])
def railfence_encrypt():
    text = request.form.get("inputPlainText", "")
    key_raw = request.form.get("inputKeyPlain", "")
    try:
        key = int(key_raw)
        cipher = RailFenceCipher()
        encrypted_text = cipher.rail_fence_encrypt(text, key)
        return render_template(
            "railfence.html",
            plain_text=text,
            key_plain=key_raw,
            encrypted_text=encrypted_text,
        )
    except ValueError as exc:
        return render_template(
            "railfence.html",
            plain_text=text,
            key_plain=key_raw,
            error_encrypt=str(exc),
        ), 400


@app.route("/railfence/decrypt", methods=["POST"])
def railfence_decrypt():
    text = request.form.get("inputCipherText", "")
    key_raw = request.form.get("inputKeyCipher", "")
    try:
        key = int(key_raw)
        cipher = RailFenceCipher()
        decrypted_text = cipher.rail_fence_decrypt(text, key)
        return render_template(
            "railfence.html",
            cipher_text=text,
            key_cipher=key_raw,
            decrypted_text=decrypted_text,
        )
    except ValueError as exc:
        return render_template(
            "railfence.html",
            cipher_text=text,
            key_cipher=key_raw,
            error_decrypt=str(exc),
        ), 400


# ==================== PLAYFAIR CIPHER ====================
@app.route("/playfair")
def playfair():
    return render_template("playfair.html")


@app.route("/playfair/encrypt", methods=["POST"])
def playfair_encrypt():
    text = request.form.get("inputPlainText", "")
    key = request.form.get("inputKeyPlain", "")
    try:
        cipher = PlayFairCipher()
        matrix = cipher.create_playfair_matrix(key)
        encrypted_text = cipher.playfair_encrypt(text, matrix)
        return render_template(
            "playfair.html",
            plain_text=text,
            key_plain=key,
            encrypted_text=encrypted_text,
            playfair_matrix=matrix,
        )
    except ValueError as exc:
        return render_template(
            "playfair.html",
            plain_text=text,
            key_plain=key,
            error_encrypt=str(exc),
        ), 400


@app.route("/playfair/decrypt", methods=["POST"])
def playfair_decrypt():
    text = request.form.get("inputCipherText", "")
    key = request.form.get("inputKeyCipher", "")
    try:
        cipher = PlayFairCipher()
        matrix = cipher.create_playfair_matrix(key)
        decrypted_text = cipher.playfair_decrypt(text, matrix)
        return render_template(
            "playfair.html",
            cipher_text=text,
            key_cipher=key,
            decrypted_text=decrypted_text,
            playfair_matrix=matrix,
        )
    except ValueError as exc:
        return render_template(
            "playfair.html",
            cipher_text=text,
            key_cipher=key,
            error_decrypt=str(exc),
        ), 400


# ==================== TRANSPOSITION CIPHER ====================
@app.route("/transposition")
def transposition():
    return render_template("transposition.html")


@app.route("/transposition/encrypt", methods=["POST"])
def transposition_encrypt():
    text = request.form.get("inputPlainText", "")
    key_raw = request.form.get("inputKeyPlain", "")
    try:
        key = int(key_raw)
        cipher = TranspositionCipher()
        encrypted_text = cipher.encrypt(text, key)
        return render_template(
            "transposition.html",
            plain_text=text,
            key_plain=key_raw,
            encrypted_text=encrypted_text,
        )
    except ValueError as exc:
        return render_template(
            "transposition.html",
            plain_text=text,
            key_plain=key_raw,
            error_encrypt=str(exc),
        ), 400


@app.route("/transposition/decrypt", methods=["POST"])
def transposition_decrypt():
    text = request.form.get("inputCipherText", "")
    key_raw = request.form.get("inputKeyCipher", "")
    try:
        key = int(key_raw)
        cipher = TranspositionCipher()
        decrypted_text = cipher.decrypt(text, key)
        return render_template(
            "transposition.html",
            cipher_text=text,
            key_cipher=key_raw,
            decrypted_text=decrypted_text,
        )
    except ValueError as exc:
        return render_template(
            "transposition.html",
            cipher_text=text,
            key_cipher=key_raw,
            error_decrypt=str(exc),
        ), 400


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050, debug=True)
