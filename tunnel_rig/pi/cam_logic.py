"""Pure helpers for cam_server.py (no OpenCV, no sockets) so they can be unit-tested on the PC."""

BOUNDARY = "frame"
REQUIRED = ("device", "width", "height", "fps", "jpeg_quality", "http_port")


def validate_config(cfg):
    """Return a cleaned copy of the camera config or raise ValueError."""
    if not isinstance(cfg, dict):
        raise ValueError("camera config must be a mapping")
    for key in REQUIRED:
        if key not in cfg:
            raise ValueError("camera config: missing '%s'" % key)
    out = dict(cfg)
    out["device"] = int(cfg["device"])
    out["width"] = max(160, min(1920, int(cfg["width"])))
    out["height"] = max(120, min(1080, int(cfg["height"])))
    out["fps"] = max(1, min(30, int(cfg["fps"])))
    out["jpeg_quality"] = max(10, min(95, int(cfg["jpeg_quality"])))
    out["http_port"] = int(cfg["http_port"])
    if not 1024 <= out["http_port"] <= 65535:
        raise ValueError("camera config: http_port must be 1024..65535")
    return out


def stream_headers():
    """Content-Type header value for the multipart MJPEG response."""
    return "multipart/x-mixed-replace; boundary=%s" % BOUNDARY


def frame_part(jpeg):
    """One multipart chunk carrying a single JPEG frame."""
    head = ("--%s\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n"
            % (BOUNDARY, len(jpeg))).encode()
    return head + jpeg + b"\r\n"
