from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('export/docx/<int:doc_id>/', views.export_docx, name='export_docx'),
    path('export/pdf/<int:doc_id>/', views.export_pdf, name='export_pdf'),
]