from django.urls import path
from . import views, student_views, trainer_views

urlpatterns = [
    # Assessment setup (admin / trainer)
    path('topics/<int:topic_pk>/assessments/add/', views.assessment_add, name='assessment_add'),
    path('assessments/<int:pk>/edit/', views.assessment_edit, name='assessment_edit'),
    path('assessments/<int:pk>/delete/', views.assessment_delete, name='assessment_delete'),

    # Student
    path('student/', student_views.student_dashboard, name='student_dashboard'),
    path('student/courses/<int:course_pk>/', student_views.student_course, name='student_course'),
    path('student/assessments/<int:pk>/', student_views.assessment_submit, name='assessment_submit'),
    path('student/files/<int:pk>/delete/', student_views.file_delete, name='file_delete'),
    path('student/results/', student_views.my_results, name='my_results'),

    # Trainer / admin evaluation
    path('trainer/', trainer_views.trainer_dashboard, name='trainer_dashboard'),
    path('submissions/', trainer_views.submission_list, name='submission_list'),
    path('submissions/<int:pk>/', trainer_views.submission_review, name='submission_review'),
]