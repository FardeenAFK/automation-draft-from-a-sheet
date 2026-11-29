"""End-to-end checks. Run:  python3 -m unittest discover tests"""
import json, os, shutil, subprocess, sys, tempfile, threading, unittest, urllib.error, urllib.request
from http.server import ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
EXPECT = ['drafts/how-to-brief-a-video-editor.md', 'social/linkedin.txt', 'social/x.txt']
BOM = b"\xef\xbb\xbf"


class ToolTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.inp, self.out = os.path.join(self.tmp, "in"), os.path.join(self.tmp, "out")
        shutil.copytree(os.path.join(ROOT, "sample"), self.inp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_tool(self, *args):
        return subprocess.run([sys.executable, os.path.join(ROOT, "run.py"), *args], capture_output=True, text=True,
                              env=dict(os.environ, AFK_INPUT=self.inp, AFK_OUT=self.out))

    def edit(self, name, change):
        p = os.path.join(self.inp, name)
        text = change(open(p, encoding="utf-8").read())
        open(p, "w", encoding="utf-8").write(text)

    def outside(self):
        """Files written anywhere in the temp folder other than the input and output folders."""
        return [n for n in os.listdir(self.tmp) if n not in ("in", "out")]

    def test_makes_every_output(self):
        r = self.run_tool()
        self.assertEqual(r.returncode, 0, r.stderr)
        for f in EXPECT:
            p = os.path.join(self.out, f)
            self.assertTrue(os.path.isfile(p), f + " was not made")
            self.assertGreater(os.path.getsize(p), 20, f + " is empty")

    def test_second_run_is_safe(self):
        self.assertEqual(self.run_tool().returncode, 0)
        r = self.run_tool()
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_excel_export_with_hidden_marker(self):
        for d, _, names in os.walk(self.inp):
            for n in names:
                p = os.path.join(d, n)
                data = open(p, "rb").read()
                open(p, "wb").write(BOM + data.replace(b"\n", b"\r\n"))
        r = self.run_tool()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for f in EXPECT:
            self.assertTrue(os.path.isfile(os.path.join(self.out, f)), f + " was not made from an Excel-style file")

    def test_never_shows_a_wall_of_code(self):
        for d, _, names in os.walk(self.inp):                    # cut every input file in half
            for n in names:
                p = os.path.join(d, n)
                data = open(p, "rb").read()
                open(p, "wb").write(data[:len(data) // 2])
        r = self.run_tool()
        self.assertNotIn("Traceback", r.stdout + r.stderr)
        self.assertEqual(self.outside(), [])

    def test_nothing_is_sent_without_a_mail_account(self):
        self.run_tool()
        env = {k: v for k, v in os.environ.items() if not k.startswith("SMTP_")}
        r = subprocess.run([sys.executable, os.path.join(ROOT, "send.py")], capture_output=True, text=True, env=dict(env, AFK_OUT=self.out))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("emails sent", r.stdout)

    def test_screen_runs_the_tool(self):
        import ui
        ui.reset()
        srv = ThreadingHTTPServer(("127.0.0.1", 0), ui.make_handler({"title": "t", "tagline": "g", "steps": []}))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = "http://127.0.0.1:%d" % srv.server_address[1]
        try:
            self.assertIn(b"Run the automation", urllib.request.urlopen(base + "/").read())
            self.assertTrue(json.load(urllib.request.urlopen(base + "/api/state"))["inputs"])
            res = json.load(urllib.request.urlopen(urllib.request.Request(base + "/api/run", data=b"{}", method="POST")))
            self.assertTrue(res["ok"], res["log"])
            made = [x["path"] for x in res["files"]]
            for f in EXPECT:
                self.assertIn(f, made)
            with self.assertRaises(urllib.error.HTTPError):                 # the screen only serves its own results
                urllib.request.urlopen(base + "/out/%2e%2e/%2e%2e/run.py")
            with self.assertRaises(urllib.error.HTTPError):                 # another website may not press Run
                urllib.request.urlopen(urllib.request.Request(base + "/api/run", data=b"{}", method="POST", headers={"Origin": "https://evil.example"}))
        finally:
            srv.shutdown()
            srv.server_close()
            shutil.rmtree(os.path.join(ROOT, "work"), ignore_errors=True)

    def test_ready_in_any_capitals(self):
        self.edit("topics.csv", lambda t: t.replace(",ready", ", READY "))
        self.assertIn("2 drafts written", self.run_tool().stdout)

    def test_two_topics_in_another_alphabet_get_two_files(self):
        self.edit("topics.csv", lambda t: t.replace("How to brief a video editor", "日本語").replace("Five signs your website is losing leads", "한국어"))
        self.run_tool()
        names = os.listdir(os.path.join(self.out, "drafts"))
        self.assertEqual(len(names), 2)
        self.assertFalse([n for n in names if n.startswith(".")])

    def test_an_empty_blog_makes_no_social_posts(self):
        self.edit("finished-blog.md", lambda t: "# Only a title")
        r = self.run_tool()
        self.assertEqual(r.returncode, 0)
        self.assertIn("No social posts", r.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.out, "social", "linkedin.txt")))

if __name__ == "__main__":
    unittest.main()
