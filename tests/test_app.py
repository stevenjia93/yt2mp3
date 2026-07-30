import unittest

from yt2mp3.app import app


class AppTestCase(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True)
        self.client = app.test_client()

    def test_index(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"yt2mp3", response.data)

    def test_download_rejects_invalid_url(self):
        response = self.client.post("/download", json={"url": "not-a-url"})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json(), {"error": "链接格式不对"})


if __name__ == "__main__":
    unittest.main()
