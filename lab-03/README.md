# Bài 3: Lập Trình Giao Diện Ứng Dụng Bảo Mật (`D:\Lap03`)

Project hoàn chỉnh cho tất cả các bài thực hành (3.5) và bài tập mở rộng (3.6) của **Bài 3: Lập trình giao diện ứng dụng bảo mật** bằng Python, PyQt5, QtDesigner và Flask API.

## Cấu trúc thư mục

- `api.py`: Flask API server cung cấp đầy đủ các endpoint cho **RSA**, **ECC**, và 5 hệ mã cổ điển (**Caesar, Vigenère, Rail Fence, Playfair, Transposition** — tương thích 100% với `lab-02/api.py`).
- `cipher/`:
  - `cipher/rsa/`: Cài đặt thuật toán mã hóa & chữ ký số RSA (`RSACipher`) và thư mục `keys/` chứa `publicKey.pem`, `privateKey.pem`.
  - `cipher/ecc/`: Cài đặt chữ ký số ECC (`ECCCipher`) và thư mục `keys/` chứa `publicKey.pem`, `privateKey.pem`.
  - `cipher/caesar/`, `vigenere/`, `railfence/`, `playfair/`, `transposition/`: Các thuật toán mật mã cổ điển.
- `ui/`: Các file thiết kế QtDesigner (`.ui`) và file Python tương ứng biên dịch bằng `pyuic5 -x`.
- `platforms/`: Thư mục chứa plugin nền tảng Qt5 (`qwindows.dll`, `qoffscreen.dll`, ...).
- Các ứng dụng giao diện desktop PyQt5:
  - **3.5.1 Bài thực hành 01**: `caesar_cipher.py` (giao diện `ui/caesar.ui`)
  - **3.5.2 Bài thực hành 02**: `rsa_cipher.py` (giao diện `ui/rsa.ui`)
  - **3.5.3 Bài thực hành 03**: `ecc_cipher.py` (giao diện `ui/ecc.ui`)
  - **3.6 Bài tập mở rộng - Câu 01**:
    - `vigenere_cipher.py` (giao diện `ui/vigenere.ui`)
    - `railfence_cipher.py` (giao diện `ui/railfence.ui`)
    - `playfair_cipher.py` (giao diện `ui/playfair.ui`)
    - `transposition_cipher.py` (giao diện `ui/transposition.ui`)
  - **3.6 Bài tập mở rộng - Câu 02**:
    - `rsa_ecc_signature.py` (giao diện `ui/rsa_ecc_signature.ui` — tạo và xác minh chữ ký số RSA & ECC trên cùng một màn hình)

## Hướng dẫn cài đặt và chạy

### 1. Cài đặt thư viện
```powershell
cd D:\Lap03
pip install -r .\requirements.txt
```

### 2. Chạy Flask API server (Terminal 1)
```powershell
cd D:\Lap03
python .\api.py
```
Server sẽ lắng nghe tại `http://127.0.0.1:5000`.

### 3. Chạy các ứng dụng giao diện PyQt5 (Terminal 2)
```powershell
cd D:\Lap03
python .\caesar_cipher.py
python .\rsa_cipher.py
python .\ecc_cipher.py
python .\vigenere_cipher.py
python .\railfence_cipher.py
python .\playfair_cipher.py
python .\transposition_cipher.py
python .\rsa_ecc_signature.py
```

## Chạy kiểm thử tự động
```powershell
cd D:\Lap03
python -m unittest discover -s tests -v
```
