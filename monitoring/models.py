from django.db import models
import uuid

class Metric(models.Model):
    request_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True, db_index=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    path = models.CharField(max_length=500)
    method = models.CharField(max_length=10)
    status_code = models.PositiveIntegerField()
    response_time_ms = models.FloatField()
    request_size = models.PositiveIntegerField()
    response_size = models.BigIntegerField()
    user_id = models.CharField(unique=True, null=True, max_length=150)
    query_count = models.IntegerField()
    query_time_ms = models.FloatField()

    def __str__(self):
        return f"{self.method} {self.path} - {self.response_time_ms}ms"

    class Meta:
        db_table = 'metrics'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['timestamp', 'path']),
            models.Index(fields=['path', 'method', 'timestamp']),
            models.Index(fields=['status_code', 'timestamp']),
            models.Index(fields=['user_id', 'timestamp']),
        ]


