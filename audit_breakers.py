
import unittest
import time
import tempfile
import re
from pathlib import Path
from app import app, init
from unittest.mock import patch


class BreakerTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()

        app.config.update(
            TESTING=True,
            DATABASE=str(Path(self.temp.name) / "audit.db")
        )

        self.client = app.test_client()

        with app.app_context():
            init()

    def tearDown(self):
        self.temp.cleanup()

    def test_AB01(self):

        print("\nAB-01: Login rate limiting")

        statuses = []

        for attempt in range(10):

            response = self.client.get("/")

            csrf = re.search(
                rb'name="csrf" value="([^"]+)"',
                response.data
            ).group(1).decode()

            response = self.client.post("/login", data={
                "username": "user1",
                "password": "incorrect-password",
                "csrf": csrf
            })

            statuses.append(response.status_code)

            print("Attempt", attempt + 1,
                  "Status:", response.status_code)

        if all(status == 401 for status in statuses):
            print("Finding: No rate limiting observed")
        else:
            print("Finding: Review response statuses")

        self.assertEqual(len(statuses), 10)


    def test_AB02(self):

        response = self.client.get("/")

        csrf = re.search(
            rb'name="csrf" value="([^"]+)"',
            response.data
        ).group(1).decode()

        response = self.client.post("/login", data={
            "username": "user1",
            "password": "user1-Demo123!",
            "csrf": csrf
        })

        self.assertEqual(response.status_code, 302)

        cookie = self.client.get_cookie("sid")

        self.assertIsNotNone(cookie)

        print("\nAB-02: Cookie security")
        print("HttpOnly:", cookie.http_only)
        print("SameSite:", cookie.same_site)
        print("Secure:", cookie.secure)

        if not cookie.secure:
            print("Finding: Secure flag is disabled")
        else:
            print("Finding: Secure flag is enabled")

    
    def test_AB03(self):

        start = time.time()

        with patch("app.time.time", return_value=start) as clock:

            response = self.client.get("/")

            csrf = re.search(
                rb'name="csrf" value="([^"]+)"',
                response.data
            ).group(1).decode()

            response = self.client.post("/login", data={
                "username": "user1",
                "password": "user1-Demo123!",
                "csrf": csrf
            })

            self.assertEqual(response.status_code, 302)

            print("\nAB-03: Absolute session lifetime")

            for interval in range(1, 26):

                clock.return_value = start + interval * 1200

                response = self.client.get("/tasks")

                print("Minutes elapsed:", interval * 20,
                      "Status:", response.status_code)

                if response.status_code != 200:
                    break

            if response.status_code == 200:
                print("Finding: Session remains active after 500 minutes")
            else:
                print("Finding: Session access was interrupted")




if __name__ == "__main__":
    unittest.main()
