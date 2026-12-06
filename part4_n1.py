import django.db
from django.db import connection
from core.models import Employee, Course

print("=== Unoptimized ===")
django.db.reset_queries()
for emp in Employee.objects.all():
    print(f"Employee: {emp.first_name}, Department: {emp.department.name}")

print("Total Queries Executed (Unoptimized):", len(connection.queries))

print("=== select_related ===")
django.db.reset_queries()
for emp in Employee.objects.select_related('department').all():
    print(f"Employee: {emp.first_name}, Department: {emp.department.name}")

print("Total Queries with select_related:", len(connection.queries))

print("=== prefetch_related ===")
django.db.reset_queries()
for course in Course.objects.prefetch_related('attendees').all():
    names = [emp.first_name for emp in course.attendees.all()]
    print(f"Course: {course.code}, Attendees: {', '.join(names)}")

print("Total Queries with prefetch_related:", len(connection.queries))