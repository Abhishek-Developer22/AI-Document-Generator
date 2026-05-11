from django.db import models
from django.contrib.auth.models import User

class GeneratedDocument(models.Model):
    # Link document to a specific user
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    content = models.TextField()
    doc_type = models.CharField(max_length=50) # Resume, Letter, etc.
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.user.username}"