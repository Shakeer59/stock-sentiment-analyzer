from django.db import models

# Create your models here.
class Query(models.Model):
    query = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f"{self.query} @ {self.created_at}"
