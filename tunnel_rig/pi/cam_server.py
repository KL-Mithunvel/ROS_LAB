"""USB camera -> MJPEG over HTTP, for the PC control panel. Separate from rig_server.py so a
camera fault can never affect the motor failsafe.

Run:  python3 cam_server.py [cam_config.yaml]      Stream: http://<pi>:<http_port>/stream
SIGTERM / Ctrl+C close the camera cleanly (a hard kill can wedge cheap UVC cameras until replug).
"""
import os
import signal
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import cv2
import yaml

from cam_logic import frame_part, stream_headers, validate_config


class Grabber(threading.Thread):
    """Reads the camera, keeps the newest JPEG, reopens the device if it drops."""

    def __init__(self, cfg):
        super().__init__(daemon=True)
        self.cfg = cfg
        self.cond = threading.Condition()
        self.jpeg = None
        self.count = 0
        self.stop = threading.Event()

    def _open(self):
        cap = cv2.VideoCapture(self.cfg["device"], cv2.CAP_V4L2)
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.cfg["width"])
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.cfg["height"])
        cap.set(cv2.CAP_PROP_FPS, self.cfg["fps"])
        return cap

    def run(self):
        gap = 1.0 / self.cfg["fps"]
        params = [cv2.IMWRITE_JPEG_QUALITY, self.cfg["jpeg_quality"]]
        cap = None
        try:
            while not self.stop.is_set():
                if cap is None:
                    cap = self._open()
                    if not cap.isOpened():
                        print("[cam] cannot open /dev/video%d, retrying" % self.cfg["device"], flush=True)
                        cap.release()
                        cap = None
                        self.stop.wait(2)
                        continue
                    print("[cam] camera open", flush=True)
                t0 = time.monotonic()
                ok, frame = cap.read()
                if not ok:
                    print("[cam] read failed, reopening", flush=True)
                    cap.release()
                    cap = None
                    self.stop.wait(1)
                    continue
                ok, buf = cv2.imencode(".jpg", frame, params)
                if ok:
                    with self.cond:
                        self.jpeg = buf.tobytes()
                        self.count += 1
                        self.cond.notify_all()
                self.stop.wait(max(0.0, gap - (time.monotonic() - t0)))
        finally:
            if cap is not None:
                cap.release()
                print("[cam] camera closed", flush=True)

    def wait_new(self, last_count, timeout=2.0):
        """Block until a frame newer than last_count exists; return (count, jpeg) or (last, None)."""
        with self.cond:
            self.cond.wait_for(lambda: self.jpeg is not None and self.count != last_count, timeout)
            if self.jpeg is None or self.count == last_count:
                return last_count, None
            return self.count, self.jpeg


def make_handler(grabber):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):      # keep the journal quiet
            pass

        def do_GET(self):
            if self.path == "/snapshot.jpg":
                _, jpeg = grabber.wait_new(-1, 3.0)
                if jpeg is None:
                    self.send_error(503, "no frame")
                    return
                self.send_response(200)
                self.send_header("Content-Type", "image/jpeg")
                self.send_header("Content-Length", str(len(jpeg)))
                self.end_headers()
                self.wfile.write(jpeg)
            elif self.path == "/stream":
                self.send_response(200)
                self.send_header("Content-Type", stream_headers())
                self.send_header("Cache-Control", "no-cache")
                self.end_headers()
                last = -1
                try:
                    while not grabber.stop.is_set():
                        last, jpeg = grabber.wait_new(last)
                        if jpeg is not None:
                            self.wfile.write(frame_part(jpeg))
                except OSError:
                    pass
            else:
                self.send_error(404)
    return Handler


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "cam_config.yaml")
    with open(path, encoding="utf-8") as fh:
        cfg = validate_config(yaml.safe_load(fh))
    grabber = Grabber(cfg)
    grabber.start()
    server = ThreadingHTTPServer(("", cfg["http_port"]), make_handler(grabber))
    server.daemon_threads = True

    def shutdown(signum, frame):
        grabber.stop.set()
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, shutdown)
    signal.signal(signal.SIGINT, shutdown)
    print("[cam] serving http://0.0.0.0:%d/stream" % cfg["http_port"], flush=True)
    try:
        server.serve_forever()
    finally:
        grabber.stop.set()
        grabber.join(timeout=5)             # releases the camera before the process exits


if __name__ == "__main__":
    main()
