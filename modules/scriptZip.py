import zlib
import base64

def compress_or_decompress(text: str) -> str:
    """
    입력 문자열을 압축하거나(base64 반환),
    base64 압축 문자열이면 풀어서 원래 문자열을 반환한다.
    """
    try:
        # base64로 디코딩 시도
        decoded = base64.b64decode(text)
        # zlib으로 압축 해제 시도
        decompressed = zlib.decompress(decoded).decode("utf-8")
        return decompressed
    except Exception:
        # base64/zlib 해제가 실패하면 -> 새로 압축
        compressed = zlib.compress(text.encode("utf-8"))
        encoded = base64.b64encode(compressed).decode("utf-8")
        return encoded


if __name__ == "__main__":
    # 사용 예시
    original = "def hello():\n    print('Hello, world!')"

    # 압축
    compressed_str = compress_or_decompress(original)
    print("압축된 문자열:", compressed_str)

    # 복원
    decompressed_str = compress_or_decompress(compressed_str)
    print("복원된 문자열:\n", decompressed_str)