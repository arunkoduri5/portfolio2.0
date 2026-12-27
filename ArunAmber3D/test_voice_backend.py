import os, tempfile, unittest
from unittest.mock import patch
from fastapi.testclient import TestClient

tmp = tempfile.TemporaryDirectory()
os.environ.update(DATABASE=tmp.name + "/site.db", LLM_KEY="", STT_KEY="", EMBED_KEY="")
import main
client = TestClient(main.app)
headers = {"X-Portfolio": "1"}

class VoiceTests(unittest.TestCase):
    def test_local_conversation(self):
        for question, expected in [("Hello","Hello!"),("Compare projects","Smart Vehicle"),("AgriCloud","Firebase"),("What is his CGPA?","8.1")]:
            r = client.post("/ask", headers=headers, json={"question":question,"mode":"Recruiter"})
            self.assertEqual(r.status_code,200)
            self.assertEqual(r.json()["mode"],"local")
            self.assertIn(expected,r.json()["text"])
    def test_status_and_unconfigured_voice(self):
        self.assertEqual(client.get("/ask/status").json(), {"aiConfigured":False,"transcriptionConfigured":False})
        r=client.post("/transcribe",headers=headers,files={"audio":("question.webm",b"x"*100,"audio/webm")})
        self.assertEqual(r.status_code,503)
    @patch.dict(os.environ, {"STT_KEY":"mock-key"})
    @patch("main.httpx.post")
    def test_voice_transcription(self, post):
        post.return_value.json.return_value={"text":"Tell me about Arun"}
        r=client.post("/transcribe",headers=headers,files={"audio":("question.webm",b"x"*100,"audio/webm")})
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json()["text"],"Tell me about Arun")
        self.assertEqual(post.call_args.kwargs["headers"]["Authorization"],"Bearer mock-key")
        self.assertTrue(client.get("/ask/status").json()["transcriptionConfigured"])

if __name__ == "__main__":
    unittest.main()
