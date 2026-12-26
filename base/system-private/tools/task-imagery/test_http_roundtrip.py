"""Real-HTTP round trip: the real JengoWork client + run_workflow against a local fake JengoWork server.

Proves what the unit tests (duck-typed fake API) cannot: the multipart upload really carries the bytes and the
filename, comments and status moves are real JSON requests with the Authorization header, the attachment
download route works, and the whole routine works end to end over a socket. No external network.
"""
import json
import sys
import tempfile
import threading
import unittest
from email.parser import BytesParser
from email.policy import default as email_default
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import input_gate as gate  # noqa: E402  (emulates the TaskManager human-input gate, task 5426)
import task_imagery as ti  # noqa: E402

DESC = ("## Acceptance Criteria\n- [ ] Mobile hero image generated and approved\n\n"
        "Mobile hero: ChatGPT file `file_00000000330481f4844fb7535bd071bf`; target: `demo-mobile-hero.png`\n")


class FakeJengoWork(ThreadingHTTPServer):
    def __init__(self):
        super().__init__(("<ip-address>", 0), self.Handler)
        self.task = {"id": 5001, "name": "Implement imagery for Demo: Demo page", "description": DESC, "status": {"status": "busy"}}
        self.comments, self.attachments, self.requests = [], [], []  # attachments: dict(id, name, data)

    @property
    def base(self):
        return f"http://<ip-address>:{self.server_address[1]}"

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):  # keep test output quiet
            pass

        def _send(self, code, body, ctype="application/json"):
            raw = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _body(self):
            return self.rfile.read(int(self.headers.get("Content-Length") or 0))

        def _auth(self):
            self.server.requests.append((self.command, self.path, self.headers.get("Authorization")))
            return self.headers.get("Authorization") == "test-key"

        def do_GET(self):
            s = self.server
            if not self._auth():
                return self._send(401, {"err": "unauthorized"})
            if self.path == "/api/v2/task/5001":
                return self._send(200, s.task)
            if self.path == "/api/v2/task/5001/comment":
                return self._send(200, {"comments": s.comments})
            if self.path == "/api/items/5001/attachments":
                return self._send(200, [{"fileName": a["name"], "contentType": "image/png",
                                         "latest": {"id": a["id"], "versionNumber": 1, "sizeBytes": len(a["data"]), "uploadedByName": "Jengo"},
                                         "olderVersions": []} for a in s.attachments])
            if self.path.startswith("/api/attachments/"):
                att = next(a for a in s.attachments if a["id"] == int(self.path.rsplit("/", 1)[1]))
                return self._send(200, att["data"], "image/png")
            if self.path.startswith("/api/v2/list/"):
                return self._send(200, {"tasks": []})
            self._send(404, {"err": "nope"})

        def do_POST(self):
            s = self.server
            if not self._auth():
                return self._send(401, {"err": "unauthorized"})
            body = self._body()
            if self.path == "/api/items/5001/attachments":
                msg = BytesParser(policy=email_default).parsebytes(b"Content-Type: " + self.headers["Content-Type"].encode() + b"\r\n\r\n" + body)
                part = next(p for p in msg.iter_parts() if p.get_param("name", header="content-disposition") == "file")
                s.attachments.append({"id": 100 + len(s.attachments), "name": part.get_filename(), "data": part.get_payload(decode=True)})
                return self._send(200, {"ok": True})
            if self.path == "/api/v2/task/5001/comment":
                text = json.loads(body)["comment_text"]
                s.comments.append({"comment_text": text, "user": {"username": "Jengo"}})
                return self._send(200, {"id": str(len(s.comments)), "date": "1"})
            self._send(404, {"err": "nope"})

        def do_PUT(self):
            s = self.server
            if not self._auth():
                return self._send(401, {"err": "unauthorized"})
            want = json.loads(self._body())["status"]
            # the real server answers 422 `input_summary` when an agent moves a task into a human lane without a
            # newest comment that leads with the one-line ask (every comment posted through the API here is Jengo's)
            newest = s.comments[-1]["comment_text"] if s.comments else None
            refused = gate.violation(want, newest, s.task["id"])
            if refused:
                return self._send(422, refused)
            s.task["status"] = {"status": want}
            self._send(200, s.task)


class RoundTripTests(unittest.TestCase):
    def setUp(self):
        self.srv = FakeJengoWork()
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        env = mock.patch.dict("os.environ", {"TASK_IMAGERY_OUT": self.tmp.name, "TASK_IMAGERY_LEDGER": str(Path(self.tmp.name) / "l.jsonl"),
                                             "JENGO_IMAGE_INBOX": str(Path(self.tmp.name) / "inbox"), "JENGO_IMAGE_LIBRARY": str(Path(self.tmp.name) / "lib")})
        env.start()
        self.addCleanup(env.stop)
        self.api = ti.JengoWork(self.srv.base, key="test-key")
        # no real internet from a unit test: the WordPress media search is a no-op here
        p = mock.patch.object(ti, "search_wp_media", return_value=[])
        p.start()
        self.addCleanup(p.stop)

    def test_inbox_file_with_the_exact_target_name_is_attached_over_real_http_and_task_stays_busy(self):
        inbox = Path(self.tmp.name) / "inbox"
        inbox.mkdir()
        payload = b"\x89PNG\r\n\x1a\n" + bytes(range(256)) * 40  # binary, includes bytes that would break a text-mode upload
        (inbox / "demo-mobile-hero.png").write_bytes(payload)

        res = ti.run_workflow(self.api, "5001", apply=True)

        self.assertEqual(res["outcome"], "ready")
        self.assertEqual([(a["name"], a["data"]) for a in self.srv.attachments], [("demo-mobile-hero.png", payload)])
        self.assertTrue(res["actions"][0]["attach"]["ok"], "size read back from the server equals the local file size")
        self.assertEqual(len(self.srv.comments), 1)
        self.assertTrue(self.srv.comments[0]["comment_text"].startswith(ti.MARKER))
        self.assertEqual(self.srv.task["status"]["status"], "busy", "ready on a busy task needs no move")
        self.assertTrue(all(auth == "test-key" for _, _, auth in self.srv.requests), "every request carried the Authorization header")

        # the brief now sees the asset as satisfied, and a second run is a no-op
        brief = ti.build_brief(self.api, "5001")
        self.assertEqual(brief["missing_count"], 0)
        self.assertEqual(ti.run_workflow(self.api, "5001", apply=True)["outcome"], "already-ran")
        self.assertEqual(len(self.srv.comments), 1)

    def test_generated_candidate_is_uploaded_commented_and_the_task_waits_for_a_human(self):
        self.srv.task["description"] = "We need photos of the demo page."
        self.srv.task["name"] = "Add pictures for the demo page"

        def fake_generate(prompt, role, dest, quality="medium", **kw):
            dest.write_bytes(b"\x89PNGgenerated" + bytes(range(256)))
            return {"ok": True, "model": "gpt-image-1", "size": "1536x1024", "bytes": 267, "path": str(dest)}

        with mock.patch.object(ti, "generate_image", side_effect=fake_generate), \
                mock.patch.object(ti, "realism_check", return_value={"checked": True, "plausible": True, "issues": []}):
            res = ti.run_workflow(self.api, "5001", apply=True, allow_generic=True)

        self.assertEqual(res["outcome"], "needs-approval")
        self.assertEqual(len(self.srv.attachments), 1)
        self.assertTrue(self.srv.attachments[0]["name"].startswith("AI-candidate-"))
        self.assertEqual(self.srv.task["status"]["status"], "needs input", "the server's input_summary gate let the move through")
        self.assertEqual(res["status_move"]["status"], "needs input")
        self.assertTrue(res["status_move"]["moved"])
        self.assertTrue(res["waiting_on_human"])
        self.assertTrue(gate.is_valid_input_summary(self.srv.comments[0]["comment_text"]))
        self.assertIn("Nothing was published", self.srv.comments[0]["comment_text"])

        # a human approves; promote() re-attaches it under the final name using the real download route
        promoted = ti.promote(self.api, "5001", self.srv.attachments[0]["name"])
        self.assertTrue(promoted["ok"])
        self.assertEqual(self.srv.attachments[-1]["name"], promoted["as"])
        self.assertEqual(self.srv.attachments[-1]["data"], self.srv.attachments[0]["data"])
        self.assertFalse(promoted["as"].startswith("AI-candidate-"))

    def test_blocked_missing_over_real_http_moves_to_needs_input_and_a_rerun_sees_the_collapsed_report(self):
        res = ti.run_workflow(self.api, "5001", apply=True)  # nothing in the inbox, the asset only exists in ChatGPT
        self.assertEqual(res["outcome"], "blocked-missing")
        self.assertEqual(self.srv.task["status"]["status"], "needs input")
        self.assertTrue(res["waiting_on_human"])
        text = self.srv.comments[0]["comment_text"]
        self.assertTrue(text.startswith(gate.PREFIX) and "<details>" in text and ti.MARKER in text)
        # idempotency still works although the comment no longer STARTS with the marker
        self.assertEqual(ti.run_workflow(self.api, "5001", apply=True)["outcome"], "already-ran")
        self.assertEqual(len(self.srv.comments), 1)
        self.assertEqual(ti.build_brief(self.api, "5001")["workflow_state"]["posted"], True)

    def test_a_move_the_server_refuses_is_reported_and_the_task_stays_put(self):
        legacy = "[IMAGERY] Missing-imagery workflow: the approved images could not be found from here."  # the shape before the review
        with mock.patch.object(ti, "build_comment", return_value=legacy):
            res = ti.run_workflow(self.api, "5001", apply=True)
        self.assertEqual(res["outcome"], "blocked-missing")
        self.assertEqual(self.srv.task["status"]["status"], "busy", "the server refused the move")
        self.assertEqual((res["status_move"]["http"], res["status_move"]["gate"], res["status_move"]["moved"]), (422, "input_summary", False))
        self.assertFalse(res["waiting_on_human"])

    def test_generic_keyword_hit_writes_nothing_over_real_http(self):
        self.srv.task["name"] = "Add an orb face image picker to the demo admin"
        self.srv.task["description"] = "Admins pick the orb face image with the normal media picker."
        res = ti.run_workflow(self.api, "5001", apply=True)
        self.assertEqual(res["outcome"], "generic-needs-confirmation")
        self.assertEqual((self.srv.comments, self.srv.attachments), ([], []))
        self.assertEqual(self.srv.task["status"]["status"], "busy")
        self.assertEqual([m for m, _, _ in self.srv.requests if m != "GET"], [], "not a single write request left this tool")

    def test_sibling_task_attachment_is_pulled_over_the_download_route(self):
        # the same target filename exists on another task of the list
        self.srv.attachments.append({"id": 900, "name": "demo-mobile-hero.png", "data": b"sibling-bytes"})
        index = {"demo-mobile-hero.png": [{"task": "4999", "att": 900, "name": "demo-mobile-hero.png"}]}
        cand = ti.search_sibling_tasks(index, {"target": "demo-mobile-hero.png"})[0]
        path = ti.materialize(self.api, cand, "5001")
        self.assertEqual(path.read_bytes(), b"sibling-bytes")

    def test_wrong_key_is_rejected_loudly(self):
        bad = ti.JengoWork(self.srv.base, key="wrong")
        with self.assertRaises(Exception):
            bad.get_task("5001")


if __name__ == "__main__":
    unittest.main()
