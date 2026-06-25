import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from accounts.models import User
from academics.models import SchoolClass
from students.models import Student


@pytest.fixture
def admin_user(db):
    return User.objects.create_user(
        username="admin1", email="admin1@edumanage.test", password="StrongPass123!", role=User.Role.ADMIN
    )


@pytest.fixture
def api_client(admin_user):
    client = APIClient()
    client.force_authenticate(user=admin_user)
    return client


@pytest.fixture
def school_class(db):
    return SchoolClass.objects.create(name="Grade 10", section="A", capacity=40)


@pytest.mark.django_db
class TestStudentAPI:
    def test_create_student(self, api_client, school_class):
        payload = {
            "student_id": "STU-0001",
            "roll_number": "1",
            "first_name": "Asha",
            "last_name": "Iyer",
            "date_of_birth": "2010-05-12",
            "gender": "FEMALE",
            "email": "asha.iyer@example.com",
            "school_class": str(school_class.id),
            "admission_date": "2023-06-01",
        }
        response = api_client.post("/api/students/", payload, format="json")
        assert response.status_code == 201
        assert Student.objects.count() == 1

    def test_duplicate_roll_number_in_same_class_rejected(self, api_client, school_class):
        Student.objects.create(
            student_id="STU-0010", roll_number="5", first_name="A", last_name="B",
            date_of_birth="2010-01-01", gender="MALE", email="a@example.com",
            school_class=school_class, admission_date="2023-01-01",
        )
        payload = {
            "student_id": "STU-0011", "roll_number": "5", "first_name": "C", "last_name": "D",
            "date_of_birth": "2010-01-01", "gender": "MALE", "email": "c@example.com",
            "school_class": str(school_class.id), "admission_date": "2023-01-01",
        }
        response = api_client.post("/api/students/", payload, format="json")
        assert response.status_code == 400

    def test_list_requires_authentication(self):
        client = APIClient()
        response = client.get("/api/students/")
        assert response.status_code == 401

    def test_search_by_name(self, api_client, school_class):
        Student.objects.create(
            student_id="STU-0020", roll_number="9", first_name="Ravi", last_name="Kumar",
            date_of_birth="2009-09-09", gender="MALE", email="ravi@example.com",
            school_class=school_class, admission_date="2022-06-01",
        )
        response = api_client.get("/api/students/?search=Ravi")
        assert response.status_code == 200
        assert response.data["count"] == 1

    def test_teacher_cannot_create_student(self, school_class):
        teacher = User.objects.create_user(
            username="t1", email="t1@edumanage.test", password="StrongPass123!", role=User.Role.TEACHER
        )
        client = APIClient()
        client.force_authenticate(user=teacher)
        payload = {
            "student_id": "STU-0030", "roll_number": "11", "first_name": "X", "last_name": "Y",
            "date_of_birth": "2010-01-01", "gender": "MALE", "email": "x@example.com",
            "school_class": str(school_class.id), "admission_date": "2023-01-01",
        }
        response = client.post("/api/students/", payload, format="json")
        assert response.status_code == 403

    def test_export_csv(self, api_client, school_class):
        Student.objects.create(
            student_id="STU-0040", roll_number="2", first_name="P", last_name="Q",
            date_of_birth="2010-01-01", gender="MALE", email="pq@example.com",
            school_class=school_class, admission_date="2023-01-01",
        )
        response = api_client.get("/api/students/export/")
        assert response.status_code == 200
        assert response["Content-Type"] == "text/csv"
