from datetime import date

from django.core.management.base import BaseCommand

from core.models import Course, Enrollment, Student


class Command(BaseCommand):
    help = "Create sample students and courses for testing."

    def handle(self, *args, **options):
        students = [
            {
                "first_name": "Ava",
                "last_name": "Patel",
                "email": "ava.patel@example.com",
                "phone_number": "+1 555 010 1001",
                "gender": "female",
                "date_of_birth": date(2004, 5, 14),
                "address": "12 Oak Street, Springfield",
                "admission_date": date(2024, 9, 2),
            },
            {
                "first_name": "Noah",
                "last_name": "Kim",
                "email": "noah.kim@example.com",
                "phone_number": "+1 555 010 1002",
                "gender": "male",
                "date_of_birth": date(2003, 11, 8),
                "address": "48 Pine Avenue, Springfield",
                "admission_date": date(2024, 9, 2),
            },
            {
                "first_name": "Mia",
                "last_name": "Garcia",
                "email": "mia.garcia@example.com",
                "phone_number": "+1 555 010 1003",
                "gender": "prefer_not_to_say",
                "date_of_birth": date(2005, 2, 20),
                "address": "5 River Road, Springfield",
                "admission_date": date(2025, 1, 13),
            },
        ]
        for data in students:
            Student.objects.get_or_create(email=data["email"], defaults=data)

        courses = [
            ("Introduction to Python", "PY101", "Programming fundamentals with Python.", 12),
            ("Web Development", "WD201", "Build modern web applications.", 16),
            ("Database Design", "DB110", "Relational data modeling and SQL.", 10),
        ]
        for name, code, description, duration in courses:
            Course.objects.get_or_create(
                code=code,
                defaults={"name": name, "description": description, "duration": duration},
            )

        ava = Student.objects.get(email="ava.patel@example.com")
        python_course = Course.objects.get(code="PY101")
        Enrollment.objects.get_or_create(student=ava, course=python_course)
        self.stdout.write(self.style.SUCCESS("Sample students, courses, and an enrollment are ready."))
