from django.core.validators import RegexValidator
from django.db import models
from django.urls import reverse


phone_validator = RegexValidator(
    regex=r"^\+?[0-9\s().-]{7,20}$",
    message="Enter a valid phone number (7–20 characters).",
)


class Student(models.Model):
    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=80)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20, validators=[phone_validator])
    gender = models.CharField(
        max_length=20,
        choices=[
            ("female", "Female"),
            ("male", "Male"),
            ("non_binary", "Non-binary"),
            ("prefer_not_to_say", "Prefer not to say"),
        ],
    )
    date_of_birth = models.DateField()
    address = models.TextField()
    admission_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    def get_absolute_url(self):
        return reverse("student_detail", kwargs={"pk": self.pk})


class Course(models.Model):
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    duration = models.PositiveSmallIntegerField(help_text="Duration in weeks")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.code} — {self.name}"

    def get_absolute_url(self):
        return reverse("course_list")


class Enrollment(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        COMPLETED = "completed", "Completed"
        WITHDRAWN = "withdrawn", "Withdrawn"

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    enrollment_date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.ACTIVE)

    class Meta:
        ordering = ["-enrollment_date", "-pk"]
        constraints = [
            models.UniqueConstraint(fields=["student", "course"], name="unique_student_course_enrollment")
        ]

    def __str__(self):
        return f"{self.student} — {self.course}"
