from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, UpdateView

from .forms import CourseForm, EnrollmentForm, LoginForm, StudentForm
from .models import Course, Enrollment, Student


class StudentCreateView(LoginRequiredMixin, CreateView):
    model = Student
    form_class = StudentForm
    template_name = "core/form.html"
    extra_context = {"page_title": "Add student", "cancel_url": "student_list"}

    def form_valid(self, form):
        messages.success(self.request, "Student added successfully.")
        return super().form_valid(form)


class StudentUpdateView(LoginRequiredMixin, UpdateView):
    model = Student
    form_class = StudentForm
    template_name = "core/form.html"
    extra_context = {"page_title": "Edit student", "cancel_url": "student_list"}

    def form_valid(self, form):
        messages.success(self.request, "Student details updated.")
        return super().form_valid(form)


class StudentDeleteView(LoginRequiredMixin, DeleteView):
    model = Student
    template_name = "core/confirm_delete.html"
    success_url = reverse_lazy("student_list")
    extra_context = {"item_type": "student", "cancel_url": "student_list"}

    def form_valid(self, form):
        messages.success(self.request, "Student and associated enrollments deleted.")
        return super().form_valid(form)


class CourseCreateView(LoginRequiredMixin, CreateView):
    model = Course
    form_class = CourseForm
    template_name = "core/form.html"
    success_url = reverse_lazy("course_list")
    extra_context = {"page_title": "Add course", "cancel_url": "course_list"}

    def form_valid(self, form):
        messages.success(self.request, "Course added successfully.")
        return super().form_valid(form)


class CourseUpdateView(LoginRequiredMixin, UpdateView):
    model = Course
    form_class = CourseForm
    template_name = "core/form.html"
    success_url = reverse_lazy("course_list")
    extra_context = {"page_title": "Edit course", "cancel_url": "course_list"}

    def form_valid(self, form):
        messages.success(self.request, "Course updated successfully.")
        return super().form_valid(form)


class CourseDeleteView(LoginRequiredMixin, DeleteView):
    model = Course
    template_name = "core/confirm_delete.html"
    success_url = reverse_lazy("course_list")
    extra_context = {"item_type": "course", "cancel_url": "course_list"}

    def form_valid(self, form):
        messages.success(self.request, "Course and associated enrollments deleted.")
        return super().form_valid(form)


class EnrollmentCreateView(LoginRequiredMixin, CreateView):
    model = Enrollment
    form_class = EnrollmentForm
    template_name = "core/form.html"
    success_url = reverse_lazy("enrollment_list")
    extra_context = {"page_title": "Enroll a student", "cancel_url": "enrollment_list"}

    def form_valid(self, form):
        messages.success(self.request, "Student enrolled successfully.")
        return super().form_valid(form)


class EnrollmentUpdateView(LoginRequiredMixin, UpdateView):
    model = Enrollment
    form_class = EnrollmentForm
    template_name = "core/form.html"
    success_url = reverse_lazy("enrollment_list")
    extra_context = {"page_title": "Update enrollment", "cancel_url": "enrollment_list"}

    def form_valid(self, form):
        messages.success(self.request, "Enrollment updated successfully.")
        return super().form_valid(form)


class EnrollmentDeleteView(LoginRequiredMixin, DeleteView):
    model = Enrollment
    template_name = "core/confirm_delete.html"
    success_url = reverse_lazy("enrollment_list")
    extra_context = {"item_type": "enrollment", "cancel_url": "enrollment_list"}

    def form_valid(self, form):
        messages.success(self.request, "Enrollment deleted.")
        return super().form_valid(form)


class StudentLoginView(LoginView):
    template_name = "registration/login.html"
    authentication_form = LoginForm


def logout_view(request):
    if request.method != "POST":
        return redirect("dashboard")
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("login")


@login_required
def dashboard(request):
    context = {
        "student_count": Student.objects.count(),
        "course_count": Course.objects.count(),
        "enrollment_count": Enrollment.objects.count(),
        "active_enrollment_count": Enrollment.objects.filter(status=Enrollment.Status.ACTIVE).count(),
        "recent_students": Student.objects.order_by("-created_at")[:5],
        "recent_enrollments": Enrollment.objects.select_related("student", "course")[:6],
    }
    return render(request, "core/dashboard.html", context)


@login_required
def student_list(request):
    query = request.GET.get("q", "").strip()
    students = Student.objects.all()
    if query:
        students = students.filter(
            Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(email__icontains=query)
        )
        if query.isdigit():
            students = students | Student.objects.filter(pk=int(query))
    return render(request, "core/student_list.html", {"students": students.distinct(), "query": query})


@login_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    enrollments = student.enrollments.select_related("course")
    return render(request, "core/student_detail.html", {"student": student, "enrollments": enrollments})


@login_required
def course_list(request):
    query = request.GET.get("q", "").strip()
    courses = Course.objects.annotate(student_count=Count("enrollments"))
    if query:
        courses = courses.filter(
            Q(name__icontains=query) | Q(code__icontains=query) | Q(description__icontains=query)
        )
    return render(request, "core/course_list.html", {"courses": courses, "query": query})


@login_required
def enrollment_list(request):
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    enrollments = Enrollment.objects.select_related("student", "course")
    if status in Enrollment.Status.values:
        enrollments = enrollments.filter(status=status)
    if query:
        enrollments = enrollments.filter(
            Q(student__first_name__icontains=query)
            | Q(student__last_name__icontains=query)
            | Q(course__name__icontains=query)
            | Q(course__code__icontains=query)
        )
    return render(
        request,
        "core/enrollment_list.html",
        {"enrollments": enrollments, "query": query, "status": status},
    )


@login_required
def course_students(request, pk):
    course = get_object_or_404(Course, pk=pk)
    enrollments = course.enrollments.select_related("student")
    return render(
        request,
        "core/course_students.html",
        {"course": course, "enrollments": enrollments},
    )
