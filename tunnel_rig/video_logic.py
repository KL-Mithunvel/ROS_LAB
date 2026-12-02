"""Pure helpers for the panel's camera view: split an MJPEG byte stream into JPEG frames.

No GUI and no network here so it can be unit-tested.
"""
SOI = b"\xff\xd8"      # JPEG start of image
EOI = b"\xff\xd9"      # JPEG end of image (FF bytes inside the data are stuffed, so this is unambiguous)
MAX_BUFFER = 4_000_000


def stream_url(host, port):
    return f"http://{host}:{int(port)}/stream"


class MjpegParser:
    """Feed raw bytes with feed(); it returns the complete JPEG frames found so far."""

    def __init__(self, max_buffer=MAX_BUFFER):
        self._buf = bytearray()
        self._max = max_buffer

    def feed(self, data):
        self._buf += data
        frames = []
        while True:
            start = self._buf.find(SOI)
            if start < 0:
                keep = 1 if self._buf.endswith(b"\xff") else 0   # SOI may be split across chunks
                del self._buf[:len(self._buf) - keep]
                break
            end = self._buf.find(EOI, start + 2)
            if end < 0:
                del self._buf[:start]       # keep the partial frame, drop what precedes it
                if len(self._buf) > self._max:
                    self._buf.clear()       # runaway/garbage stream
                break
            frames.append(bytes(self._buf[start:end + 2]))
            del self._buf[:end + 2]
        return frames
