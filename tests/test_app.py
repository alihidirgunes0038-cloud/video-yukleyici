import http.client
import tempfile
import threading
import unittest
from io import BytesIO
from pathlib import Path
from urllib.parse import quote

from app import make_server, save_video

MP4 = b"\x00\x00\x00\x18ftypisom" + bytes(5000)


class UploadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.folder = Path(cls.temp.name) / "uploads"
        cls.server = make_server(0, cls.folder, 8192)
        cls.worker = threading.Thread(target=cls.server.serve_forever)
        cls.worker.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.worker.join()
        cls.server.server_close()
        cls.temp.cleanup()

    def request(self, name=None, data=MP4, origin=None, path="/upload"):
        conn = http.client.HTTPConnection(*self.server.server_address, timeout=5)
        try:
            if name is None:
                conn.request("GET", path)
            else:
                conn.request("POST", path, data, {
                    "X-Filename": quote(name),
                    "Origin": origin or f"http://127.0.0.1:{self.server.server_port}",
                })
            result = conn.getresponse()
            result.read()
            return result.status
        finally:
            conn.close()

    def test_assets(self):
        for path in ("/", "/app.js", "/style.css"):
            self.assertEqual(self.request(path=path), 200)
        self.assertEqual(self.request(path="/app.py"), 404)

    def test_upload_and_duplicate(self):
        name = "Güneş 01.mp4"
        self.assertEqual(self.request(name), 201)
        self.assertEqual(self.request(name, MP4 + b"extra"), 409)
        self.assertEqual((self.folder / name).read_bytes(), MP4)
        self.assertEqual(self.request(path="/uploads/" + quote(name)), 404)

    def test_invalid_names(self):
        for name in ("../test.mp4", r"..\test.mov", "a.exe", "NUL.mp4", "a:b.mp4"):
            with self.subTest(name=name):
                self.assertEqual(self.request(name), 400)

    def test_invalid_data(self):
        self.assertEqual(self.request("a.mp4", b""), 400)
        self.assertEqual(self.request("a.mp4", b"fake"), 415)
        self.assertEqual(self.request("a.webm", MP4), 415)
        self.assertEqual(self.request("a.mp4", bytes(8193)), 413)
        self.assertFalse((self.folder / "a.mp4").exists())

    def test_cross_origin(self):
        self.assertEqual(self.request("foreign.mp4", origin="https://example.org"), 403)

    def test_interrupted_upload(self):
        with self.assertRaises(EOFError):
            save_video(self.folder, "partial.mov", MP4, BytesIO(b"x"), 10)
        self.assertFalse((self.folder / "partial.mov").exists())


if __name__ == "__main__":
    unittest.main()
