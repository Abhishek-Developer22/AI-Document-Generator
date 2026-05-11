import re
from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import GeneratedDocument
from .utils import generate_ai_content, extract_nlp_features
from docx import Document
from reportlab.pdfgen import canvas
from io import BytesIO
from django.contrib.auth.models import User
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter

def dashboard(request):
    if request.method == "POST":
        prompt = request.POST.get('prompt')
        doc_type = request.POST.get('doc_type')
        
        # 1. AI Generation
        raw_content = generate_ai_content(prompt, doc_type)
        
        # 2. NLP Enhancement (Title Generation)
        # Grab up to 35 characters, and use .strip() to remove trailing spaces
        short_prompt = prompt[:35].strip() 
        title = f"AI_{doc_type}_{short_prompt}..."
        
        # --- Handle User Authentication ---
        if request.user.is_authenticated:
            current_user = request.user
        else:
            # If not logged in, grab the first user in the database
            current_user = User.objects.first()
            # If no users exist at all, create a quick test user
            if not current_user:
                current_user = User.objects.create_user(username='testuser', password='testpassword')
        
        # 3. Save to Database
        doc_record = GeneratedDocument.objects.create(
            user=current_user,
            title=title,
            content=raw_content,
            doc_type=doc_type
        )
        return render(request, 'preview.html', {'doc': doc_record})
    
    return render(request, 'dashboard.html')

def export_docx(request, doc_id):
    """Upgraded Word Document Exporter with clean formatting"""
    doc_obj = GeneratedDocument.objects.get(id=doc_id)
    document = Document()
    document.add_heading(doc_obj.title, 0)
    
    text = doc_obj.content
    # Clean up the AI's raw formatting lines
    text = re.sub(r'====+', '', text)
    text = re.sub(r'----+', '', text)
    
    for line in text.split('\n'):
        line = line.strip()
        if line:
            if line.startswith('#'):
                # Format as a clean heading
                clean_heading = re.sub(r'#+\s*', '', line)
                document.add_heading(clean_heading, level=2)
            elif line.startswith('* '):
                # Format as a bullet point
                clean_bullet = line.replace('* ', '', 1).replace('**', '')
                document.add_paragraph(clean_bullet, style='List Bullet')
            else:
                # Normal paragraph (strip bold stars for clean text)
                clean_line = line.replace('**', '') 
                document.add_paragraph(clean_line)
    
    f = BytesIO()
    document.save(f)
    f.seek(0)
    
    response = HttpResponse(f.getvalue(), content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    response['Content-Disposition'] = f'attachment; filename={doc_obj.title}.docx'
    return response

def export_pdf(request, doc_id):
    """Upgraded PDF Exporter with word-wrapping and bold text translation"""
    doc_obj = GeneratedDocument.objects.get(id=doc_id)
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{doc_obj.title}.pdf"'
    
    # SimpleDocTemplate automatically handles margins and word-wrapping!
    doc = SimpleDocTemplate(response, pagesize=letter)
    styles = getSampleStyleSheet()
    flowables = []
    
    # Add the Title
    flowables.append(Paragraph(f"<b>{doc_obj.title}</b>", styles['Title']))
    flowables.append(Spacer(1, 12))
    
    # --- Format the AI Markdown Text ---
    text = doc_obj.content
    
    # 1. Convert **text** into actual HTML bold tags for the PDF
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
    
    # 2. Convert # Headings into bold text
    text = re.sub(r'### (.*)', r'<b>\1</b>', text)
    text = re.sub(r'## (.*)', r'<b>\1</b>', text)
    text = re.sub(r'# (.*)', r'<b>\1</b>', text)
    
    # 3. Remove weird divider lines
    text = re.sub(r'====+', '', text)
    text = re.sub(r'----+', '', text)

    # Build the PDF paragraph by paragraph
    for line in text.split('\n'):
        line = line.strip()
        if line: # Skip empty lines
            # Clean up bullet points
            if line.startswith('* '):
                line = line.replace('* ', '• ')
            
            # Create a wrapped paragraph and add it to the PDF
            p = Paragraph(line, styles['Normal'])
            flowables.append(p)
            flowables.append(Spacer(1, 6)) # Add a small gap between paragraphs
            
    # Compile the PDF
    doc.build(flowables)
    return response