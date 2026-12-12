import unittest
import re
import tempfile
from pathlib import Path
from app import app, init, db, digest

class AuditTests(unittest.TestCase):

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

    def test_SR04(self):

        response = self.client.get("/tasks")

        print("\nSR-04: Unauthenticated access")
        print("Expected status: 401")
        print("Actual status:", response.status_code)

        self.assertEqual(response.status_code, 401)

        response = self.client.get("/admin")

        print("Unauthenticated admin access:", response.status_code)

        self.assertEqual(response.status_code, 401)

    def test_SR04_invalid_session(self):

        self.client.set_cookie("sid", "invalid-session")

        response = self.client.get("/tasks")

        print("\nSR-04: Invalid session")
        print("Expected status: 401")
        print("Actual status:", response.status_code)

        self.assertEqual(response.status_code, 401)

    def test_SR06(self):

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

        token = self.client.get_cookie("sid").value

        response = self.client.get("/tasks")

        self.assertEqual(response.status_code, 200)

        csrf = re.search(
            rb'name="csrf" value="([^"]+)"',
            response.data
        ).group(1).decode()

        response = self.client.post("/logout", data={
            "csrf": csrf
        })

        self.assertEqual(response.status_code, 302)

        with app.app_context():
            session = db().execute(
                "SELECT * FROM sessions WHERE token=?",
                (digest(token),)
            ).fetchone()

        print("\nSR-06: Session invalidation")
        print("Expected session record: None")
        print("Actual session record:", session)

        self.assertIsNone(session)
        self.assertIsNone(self.client.get_cookie("sid"))

        response = self.client.get("/tasks")

        print("Expected status: 401")
        print("Actual status:", response.status_code)

        self.assertEqual(response.status_code, 401)

    
    def test_SR07(self):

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

        print("\nSR-07: Resource ownership")

        response = self.client.get("/tasks")

        self.assertIn(b"user1 sample task", response.data)
        self.assertNotIn(b"user2 sample task", response.data)

        response = self.client.get("/tasks/1")

        print("Expected own task status: 200")
        print("Actual status:", response.status_code)

        self.assertEqual(response.status_code, 200)

        response = self.client.get("/tasks/2")

        print("Expected other user's task status: 403")
        print("Actual status:", response.status_code)

        self.assertEqual(response.status_code, 403)

        response = self.client.get("/tasks")

        csrf = re.search(
            rb'name="csrf" value="([^"]+)"',
            response.data
        ).group(1).decode()

        response = self.client.post("/tasks/2/update", data={
            "csrf": csrf,
            "title": "Unauthorized change"
        })

        print("Expected unauthorized update: 403")
        print("Actual status:", response.status_code)

        self.assertEqual(response.status_code, 403)

        response = self.client.post("/tasks/2/delete", data={
            "csrf": csrf
        })

        print("Expected unauthorized delete: 403")
        print("Actual status:", response.status_code)

        self.assertEqual(response.status_code, 403)

        with app.app_context():
            task = db().execute(
                "SELECT title FROM tasks WHERE id=2"
            ).fetchone()

        self.assertIsNotNone(task)
        self.assertEqual(task["title"], "user2 sample task")

        print("Other user's task remains unchanged")

    
    def test_SR08(self):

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

        response = self.client.get("/admin")

        print("\nSR-08: Administrator access control")
        print("Expected standard user status: 403")
        print("Actual status:", response.status_code)

        self.assertEqual(response.status_code, 403)

        admin_client = app.test_client()

        response = admin_client.get("/")

        csrf = re.search(
            rb'name="csrf" value="([^"]+)"',
            response.data
        ).group(1).decode()

        response = admin_client.post("/login", data={
            "username": "admin",
            "password": "admin-Demo123!",
            "csrf": csrf
        })

        self.assertEqual(response.status_code, 302)

        response = admin_client.get("/admin")

        print("Expected administrator status: 200")
        print("Actual status:", response.status_code)

        self.assertEqual(response.status_code, 200)



if __name__ == "__main__":
    unittest.main()