"""Sinh các file mẫu dùng để tải lên trong test (ảnh, audio, PDF), không cần lưu file nhị phân vào git."""
import math
import struct
import uuid
import wave
import zlib
from pathlib import Path

GENERATED = Path(__file__).resolve().parent / "generated"
MB = 1024 * 1024


def _path(name: str) -> Path:
    GENERATED.mkdir(parents=True, exist_ok=True)
    return GENERATED / name


def unique(prefix: str) -> str:
    """Tên duy nhất cho dữ liệu test, để chạy lại nhiều lần không bị trùng và dễ nhận ra để dọn."""
    return f"{prefix} AT-{uuid.uuid4().hex[:6]}"


def png_image(name: str = "anh-test.png", size: int = 64) -> str:
    """Ảnh PNG hợp lệ (ô vuông màu) — dùng cho ảnh bìa sách, ảnh tác giả."""
    path = _path(name)
    if not path.exists():
        raw = b"".join(b"\x00" + bytes((30, 120, 200)) * size for _ in range(size))

        def chunk(kind: bytes, data: bytes) -> bytes:
            return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(raw))
               + chunk(b"IEND", b""))
        path.write_bytes(png)
    return str(path)


def oversized_file(name: str, size_mb: float) -> str:
    """File lớn hơn giới hạn (nội dung không quan trọng, chỉ kiểm tra dung lượng)."""
    path = _path(name)
    target = int(size_mb * MB) + 1024
    if not path.exists() or path.stat().st_size != target:
        with open(path, "wb") as f:
            f.truncate(target)
    return str(path)


def text_file(name: str, content: str = "Đây không phải file đúng định dạng") -> str:
    """File văn bản đặt sai đuôi, ví dụ nguyen-ngoc-tu.pdf hoặc giong-nam.m4a."""
    path = _path(name)
    path.write_text(content, encoding="utf-8")
    return str(path)


def wav_audio(name: str = "giong-mau.wav", seconds: float = 2.0, freq: float = 440.0) -> str:
    """File WAV hợp lệ (âm sin), dùng làm giọng mẫu hoặc audio chương."""
    path = _path(name)
    if not path.exists():
        rate = 16000
        frames = b"".join(
            struct.pack("<h", int(8000 * math.sin(2 * math.pi * freq * i / rate)))
            for i in range(int(rate * seconds))
        )
        with wave.open(str(path), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(frames)
    return str(path)


def pdf_document(name: str = "sach-test.pdf", title: str = "Chuong 1") -> str:
    """PDF hợp lệ tối giản có một trang chữ, dùng khi tạo sách mới."""
    path = _path(name)
    if not path.exists():
        text = f"BT /F1 24 Tf 72 720 Td ({title}) Tj ET".encode("latin-1")
        objects = [
            b"<< /Type /Catalog /Pages 2 0 R >>",
            b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
            b"<< /Length " + str(len(text)).encode() + b" >>\nstream\n" + text + b"\nendstream",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        ]
        out = bytearray(b"%PDF-1.4\n")
        offsets = []
        for i, body in enumerate(objects, start=1):
            offsets.append(len(out))
            out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
        xref = len(out)
        out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
        out += b"".join(f"{o:010d} 00000 n \n".encode() for o in offsets)
        out += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
        path.write_bytes(bytes(out))
    return str(path)
