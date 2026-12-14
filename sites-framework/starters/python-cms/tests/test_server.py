import copy
import http.client
import json
from pathlib import Path
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from server import make_server

PASSWORD = "Local test password 42"

class Integration(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="python-cms-test-")
        self.cookie = ""
        self.csrf = ""
        self.start()

    def start(self):
        self.server = make_server(port=0, directory=self.temp.name)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def stop(self):
        self.server.shutdown()
        self.server.server_close()
        self.server.store.close()
        self.thread.join(timeout=5)

    def tearDown(self):
        self.stop()
        self.temp.cleanup()

    def request(self, route, method="GET", body=None, extra=None):
        headers = {"Cookie": self.cookie}
        if method != "GET":
            headers.update({"Origin": self.server.public_origin, "Content-Type": "application/json", "X-CSRF-Token": self.csrf})
        headers.update(extra or {})
        if body is not None and not isinstance(body, str):
            body = json.dumps(body)
        conn = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=12)
        conn.request(method, route, body=body, headers=headers)
        res = conn.getresponse()
        status = res.status
        response_headers = dict(res.getheaders())
        if "Set-Cookie" in response_headers:
            self.cookie = response_headers["Set-Cookie"].split(";")[0]
        data = res.read().decode()
        try:
            data = json.loads(data)
        except ValueError:
            pass
        conn.close()
        return status, data, response_headers

    def session(self):
        status, data, headers = self.request("/api/session")
        self.assertEqual(status, 200)
        self.csrf = data["csrf"]
        return data, headers

    def auth(self, setup=True):
        self.session()
        status, data, _ = self.request("/api/setup" if setup else "/api/login", "POST", {"password": PASSWORD})
        self.assertEqual(status, 200)
        self.csrf = data["csrf"]

    def test_auth_csrf_origin_host_private_and_logout(self):
        self.assertEqual(self.request("/api/state")[0], 401)
        self.assertEqual(self.request("/preview/")[0], 401)
        self.assertEqual(self.request("/.local-data/state.json")[0], 404)
        data, headers = self.session()
        self.assertTrue(data["needsSetup"])
        self.assertIn("HttpOnly; SameSite=Strict", headers["Set-Cookie"])
        self.assertEqual(self.request("/api/setup", "POST", {"password": PASSWORD}, {"X-CSRF-Token": ""})[0], 403)
        self.assertEqual(self.request("/api/setup", "POST", {"password": PASSWORD}, {"Origin": "https://untrusted.example"})[0], 403)
        self.assertEqual(self.request("/api/health", extra={"Host": "untrusted.example"})[0], 403)
        self.auth()
        self.assertEqual(self.request("/api/setup", "POST", {"password": PASSWORD})[0], 409)
        self.assertEqual(self.request("/api/logout", "POST", {})[0], 200)
        self.assertEqual(self.request("/api/state")[0], 401)
        self.auth(False)
        self.assertEqual(self.request("/api/state")[0], 200)

    def test_draft_publish_conflict_restore_and_restart(self):
        self.auth()
        _, original, _ = self.request("/api/state")
        content = copy.deepcopy(original["content"])
        content["brand"]["tagline"] = "Draft visible only after approval"
        status, draft, _ = self.request("/api/state", "PUT", {"content": content, "revision": original["revision"]})
        self.assertEqual(status, 200)
        self.assertNotIn("Draft visible only", self.request("/")[1])
        self.assertIn("Draft visible only", self.request("/preview/")[1])
        self.assertEqual(self.request("/api/state", "PUT", {"content": content, "revision": original["revision"]})[0], 409)
        status, published, _ = self.request("/api/publish", "POST", {"revision": draft["revision"]})
        self.assertEqual(status, 200)
        self.assertIn("Draft visible only", self.request("/")[1])
        status, restored, _ = self.request("/api/restore", "POST", {"revision": published["revision"], "historyId": draft["history"][0]["id"]})
        self.assertEqual(status, 200)
        self.assertEqual(restored["content"]["brand"]["tagline"], original["content"]["brand"]["tagline"])
        self.assertEqual(restored["publishedRevision"], published["publishedRevision"])
        self.assertIn("Draft visible only", self.request("/")[1])
        self.stop()
        self.start()
        self.assertEqual(self.request("/api/state")[0], 401)
        self.auth(False)
        self.assertEqual(self.request("/api/state")[1]["content"]["brand"]["tagline"], original["content"]["brand"]["tagline"])
        self.assertIn("Draft visible only", self.request("/")[1])

    def test_validation_size_escape_and_preservation(self):
        self.auth()
        _, original, _ = self.request("/api/state")
        self.assertEqual(self.request("/api/state", "PUT", "{")[0], 400)
        self.assertEqual(self.request("/api/state", "PUT", {"padding": "x" * 66000})[0], 413)
        invalid = copy.deepcopy(original["content"])
        invalid["brand"]["accent"] = "red;url(https://example.com)"
        self.assertEqual(self.request("/api/state", "PUT", {"content": invalid, "revision": original["revision"]})[0], 422)
        self.assertEqual(self.request("/api/state")[1]["revision"], original["revision"])
        content = copy.deepcopy(original["content"])
        content["brand"]["tagline"] = "<script>alert(1)</script>"
        status, saved, _ = self.request("/api/state", "PUT", {"content": content, "revision": original["revision"]})
        self.assertEqual(status, 200)
        self.request("/api/publish", "POST", {"revision": saved["revision"]})
        page = self.request("/")[1]
        self.assertIn("&lt;script&gt;", page)
        self.assertNotIn("<script>alert", page)

    def test_login_rate_limit_and_single_process(self):
        self.auth()
        self.request("/api/logout", "POST", {})
        self.session()
        for _ in range(8):
            self.assertEqual(self.request("/api/login", "POST", {"password": "incorrect password 99"})[0], 401)
        self.assertEqual(self.request("/api/login", "POST", {"password": PASSWORD})[0], 429)
        with self.assertRaisesRegex(ValueError, "Directorio ocupado"):
            make_server(port=0, directory=self.temp.name)

    def test_remote_requires_https_and_local_setup(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "HTTPS"):
                make_server(host="0.0.0.0", port=0, directory=directory)
            with self.assertRaisesRegex(ValueError, "contraseña"):
                make_server(port=0, directory=directory, origin="https://example.com")
            with self.assertRaisesRegex(ValueError, "sin ruta"):
                make_server(port=0, directory=directory, origin="https://example.com/path")

if __name__ == "__main__":
    unittest.main()
