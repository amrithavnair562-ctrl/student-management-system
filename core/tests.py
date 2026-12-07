from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Course, Enrollment, Student


class StudentManagementTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="admin", password="StrongPass123!")
        cls.student = Student.objects.create(
            first_name="Sam",
            last_name="Taylor",
            email="sam@example.com",
            phone_number="+1 555 123 4567",
            gender="prefer_not_to_say",
            date_of_birth=date(2004, 3, 10),
            address="10 Example Street",
            admission_date=date(2025, 1, 6),
        )
        cls.course = Course.objects.create(
            name="Python Basics",
            code="PY101",
            description="Introductory programming",
            duration=12,
        )

    def test_dashboard_and_student_mutations_require_authentication(self):
        for url in (reverse("dashboard"), reverse("student_add"), reverse("course_add"), reverse("enrollment_add")):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 302)
                self.assertIn(reverse("login"), response.url)

    def test_application_pages_and_detail_routes_render(self):
        self.client.force_login(self.user)
        enrollment = Enrollment.objects.create(student=self.student, course=self.course)
        urls = [
            reverse("dashboard"),
            reverse("student_list"),
            reverse("student_list") + "?q=1",
            reverse("student_detail", args=[self.student.pk]),
            reverse("student_add"),
            reverse("student_edit", args=[self.student.pk]),
            reverse("student_delete", args=[self.student.pk]),
            reverse("course_list"),
            reverse("course_list") + "?q=PY101",
            reverse("course_add"),
            reverse("course_edit", args=[self.course.pk]),
            reverse("course_delete", args=[self.course.pk]),
            reverse("course_students", args=[self.course.pk]),
            reverse("enrollment_list"),
            reverse("enrollment_add"),
            reverse("enrollment_edit", args=[enrollment.pk]),
            reverse("enrollment_delete", args=[enrollment.pk]),
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_student_can_be_created_and_profile_viewed(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("student_add"),
            {
                "first_name": "Jordan",
                "last_name": "Lee",
                "email": "jordan@example.com",
                "phone_number": "555-010-1000",
                "gender": "non_binary",
                "date_of_birth": "2003-08-12",
                "address": "25 New Street",
                "admission_date": "2025-09-01",
            },
        )
        self.assertEqual(response.status_code, 302)
        student = Student.objects.get(email="jordan@example.com")
        self.assertEqual(student.pk, int(response.url.strip("/").split("/")[-1]))
        self.assertContains(self.client.get(student.get_absolute_url()), "jordan@example.com")

    def test_duplicate_enrollment_is_rejected(self):
        self.client.force_login(self.user)
        Enrollment.objects.create(student=self.student, course=self.course)
        response = self.client.post(
            reverse("enrollment_add"),
            {"student": self.student.pk, "course": self.course.pk, "status": Enrollment.Status.ACTIVE},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already enrolled")
        self.assertEqual(Enrollment.objects.count(), 1)

    def test_enrollment_status_filter_and_dashboard_counts(self):
        self.client.force_login(self.user)
        Enrollment.objects.create(
            student=self.student,
            course=self.course,
            status=Enrollment.Status.COMPLETED,
        )
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["enrollment_count"], 1)
        self.assertEqual(response.context["active_enrollment_count"], 0)
        filtered = self.client.get(reverse("enrollment_list"), {"status": "active"})
        self.assertEqual(filtered.context["enrollments"].count(), 0)

    def test_student_email_must_be_unique(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("student_add"),
            {
                "first_name": "Other",
                "last_name": "Student",
                "email": self.student.email,
                "phone_number": "555-010-1000",
                "gender": "female",
                "date_of_birth": "2003-08-12",
                "address": "25 New Street",
                "admission_date": "2025-09-01",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already exists")
        self.assertEqual(Student.objects.filter(email=self.student.email).count(), 1)

    def test_student_can_be_updated_and_deleted_after_confirmation(self):
        self.client.force_login(self.user)
        edit_url = reverse("student_edit", args=[self.student.pk])
        response = self.client.post(
            edit_url,
            {
                "first_name": "Samuel",
                "last_name": "Taylor",
                "email": self.student.email,
                "phone_number": self.student.phone_number,
                "gender": self.student.gender,
                "date_of_birth": "2004-03-10",
                "address": "10 Example Street",
                "admission_date": "2025-01-06",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.student.refresh_from_db()
        self.assertEqual(self.student.first_name, "Samuel")

        delete_url = reverse("student_delete", args=[self.student.pk])
        self.assertEqual(self.client.get(delete_url).status_code, 200)
        response = self.client.post(delete_url)
        self.assertRedirects(response, reverse("student_list"))
        self.assertFalse(Student.objects.filter(pk=self.student.pk).exists())

    def test_course_and_enrollment_can_be_managed(self):
        self.client.force_login(self.user)
        course_response = self.client.post(
            reverse("course_add"),
            {
                "name": "Data Science",
                "code": "DS205",
                "description": "Applied data science",
                "duration": 14,
            },
        )
        self.assertRedirects(course_response, reverse("course_list"))
        course = Course.objects.get(code="DS205")

        self.client.post(
            reverse("course_edit", args=[course.pk]),
            {"name": "Applied Data Science", "code": course.code, "description": course.description, "duration": 15},
        )
        course.refresh_from_db()
        self.assertEqual(course.name, "Applied Data Science")

        enrollment_response = self.client.post(
            reverse("enrollment_add"),
            {"student": self.student.pk, "course": course.pk, "status": Enrollment.Status.ACTIVE},
        )
        self.assertRedirects(enrollment_response, reverse("enrollment_list"))
        enrollment = Enrollment.objects.get(student=self.student, course=course)
        self.client.post(
            reverse("enrollment_edit", args=[enrollment.pk]),
            {"student": self.student.pk, "course": course.pk, "status": Enrollment.Status.COMPLETED},
        )
        enrollment.refresh_from_db()
        self.assertEqual(enrollment.status, Enrollment.Status.COMPLETED)

        response = self.client.post(reverse("enrollment_delete", args=[enrollment.pk]))
        self.assertRedirects(response, reverse("enrollment_list"))
        self.assertFalse(Enrollment.objects.filter(pk=enrollment.pk).exists())
        response = self.client.post(reverse("course_delete", args=[course.pk]))
        self.assertRedirects(response, reverse("course_list"))
        self.assertFalse(Course.objects.filter(pk=course.pk).exists())
