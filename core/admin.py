from django.contrib import admin

from .models import Course, Enrollment, Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("id", "first_name", "last_name", "email", "phone_number", "admission_date")
    search_fields = ("first_name", "last_name", "email")
    list_filter = ("gender", "admission_date")


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "duration")
    search_fields = ("code", "name")


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "enrollment_date", "status")
    list_filter = ("status", "enrollment_date")
    search_fields = ("student__first_name", "student__last_name", "course__name", "course__code")
