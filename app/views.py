from django.shortcuts import render , redirect , get_object_or_404
from django.db.models import Q
from django.http import JsonResponse
from .models import Student
from .forms import StudentForm
from rest_framework import viewsets, permissions
from .serializers import StudentSerializer


# Create your views here.

# WEB CRUD
def student_list(req):
    pass
    query = req.GET.get('q')
    if query:
        students = Student.objects.filter(
            Q(name__icontains=query) | Q(email__icontains=query) | Q(course__icontains=query)
        )
    else:
        students = Student.objects.all()  

    # session + cookies
    req.session['student_count'] = students.count()
    response = render(req, 'student_list.html', {'students':students})
    response.set_cookie('total_students', students.count())
    return response

def add_student(req):
    form = StudentForm(req.POST or None)
    if form.is_valid():
        student = form.save()
        # session me save
        count = req.session.get('student_count',0)
        req.session['student_count'] = count + 1
        return redirect('student_list')
    return render(req, 'student_form.html', {'form':form, 'title':'Add Student'})


def update_student(req , id):
    student = get_object_or_404(Student, id=id)
    form = StudentForm(req.POST or None, instance=student)
    if form.is_valid():
        form.save()
        return redirect('student_list')
    return render(req, 'student_form.html', {'form':form, 'title':'Update Student'})

def delete_student(req , id):
    student = get_object_or_404(Student, id=id)
    if req.method == 'POST':
        student.delete()
        count = req.session.get('student_count',0)
        if count > 0:
            req.session['student_count'] = count - 1
        return redirect('student_list')
    return render(req, 'student_confirm_delete.html', {'student':student})

#  API CRUD
class StudentViewsSet(viewsets.ModelViewSet):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    permission_classes = [permissions.IsAuthenticated]

