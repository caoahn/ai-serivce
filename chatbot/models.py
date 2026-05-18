from django.db import models


class ChatMessage(models.Model):
    user_id = models.PositiveIntegerField(db_index=True)
    message = models.TextField()
    answer = models.TextField()
    source = models.CharField(max_length=120, default='Local KB')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'Chat {self.user_id} - {self.created_at:%Y-%m-%d %H:%M}'

# Create your models here.
