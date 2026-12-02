import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pi"))

import pytest  # noqa: E402

from cam_logic import frame_part, validate_config  # noqa: E402
from panel_logic import ssh_server_command  # noqa: E402
from video_logic import MjpegParser, stream_url  # noqa: E402

JPEG1 = b"\xff\xd8" + b"\x01\x02\x03" + b"\xff\xd9"
JPEG2 = b"\xff\xd8" + b"\x09" * 5 + b"\xff\xd9"


def test_parser_single_frame_with_headers():
    assert MjpegParser().feed(frame_part(JPEG1)) == [JPEG1]


def test_parser_two_frames_in_one_chunk():
    assert MjpegParser().feed(frame_part(JPEG1) + frame_part(JPEG2)) == [JPEG1, JPEG2]


def test_parser_frame_split_across_chunks():
    data = frame_part(JPEG1)
    p = MjpegParser()
    out = []
    for i in range(0, len(data), 3):
        out += p.feed(data[i:i + 3])
    assert out == [JPEG1]


def test_parser_drops_runaway_garbage():
    p = MjpegParser(max_buffer=50)
    assert p.feed(b"\xff\xd8" + b"x" * 100) == []
    assert p.feed(frame_part(JPEG2)) == [JPEG2]


def test_stream_url():
    assert stream_url("192.168.1.11", "8081") == "http://192.168.1.11:8081/stream"


def test_frame_part_has_length():
    assert b"Content-Length: %d" % len(JPEG1) in frame_part(JPEG1)


def test_validate_config_clamps_and_requires():
    cfg = validate_config({"device": "0", "width": 5000, "height": 10, "fps": 99,
                           "jpeg_quality": 1, "http_port": 8081})
    assert (cfg["width"], cfg["height"], cfg["fps"], cfg["jpeg_quality"]) == (1920, 120, 30, 10)
    with pytest.raises(ValueError):
        validate_config({"device": 0})
    with pytest.raises(ValueError):
        validate_config({"device": 0, "width": 640, "height": 480, "fps": 15,
                         "jpeg_quality": 70, "http_port": 80})


def test_ssh_server_command_for_camera_script():
    start = ssh_server_command("start", "klm", "h", "d", script="cam_server")
    assert "python3 cam_server.py" in start[6] and "cam_server.log" in start[6]
    stop = ssh_server_command("stop", "klm", "h", "d", script="cam_server")
    assert "[c]am_server" in stop[6] and "cam_server" not in stop[6].replace("[c]am_server", "")
    with pytest.raises(ValueError):
        ssh_server_command("start", "klm", "h", "d", script="x; rm")
