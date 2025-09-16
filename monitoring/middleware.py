import time
import uuid
import logging
from .models import Metric

logger = logging.getLogger(__name__)


class PerformanceMonitoringMiddleware:
    """
    Middleware to capture performance metrics for each request.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # STEP 1: Should we monitor this request?
        if not self._should_monitor_request(request):
            return self.get_response(request)
        
        # STEP 2: Start timing
        start_time = time.perf_counter()
        
        # STEP 3: Process the request (Django handles this)
        response = self.get_response(request)
        
        # STEP 4: Calculate timing
        end_time = time.perf_counter()
        duration_ms = (end_time - start_time) * 1000
        
        # STEP 5: Collect all the data
        metric_data = {
            'request_id': uuid.uuid4(),
            'path': request.path,
            'method': request.method,
            'status_code': response.status_code,
            'response_time_ms': duration_ms,
            'request_size': self._get_request_size(request),
            'response_size': self._get_response_size(response),
            'user_id': request.user.id if request.user.is_authenticated else None,
            'query_count': 0,  # We'll implement this later
            'query_time_ms': 0.0,  # We'll implement this later
        }
        
        # STEP 6: Save to database safely
        self._save_metric(**metric_data)
        
        return response

    def _should_monitor_request(self, request):
        """
        Determine if we should monitor this request.
        Skip static files, media files, etc.
        """
        # Skip static and media files
        if request.path.startswith('/static/') or request.path.startswith('/media/'):
            return False
        
        # Skip favicon requests
        if request.path == '/favicon.ico':
            return False
            
        return True

    def _get_request_size(self, request):
        """
        Calculate the size of the incoming request.
        """
        try:
            # Get content length from headers
            content_length = request.META.get('CONTENT_LENGTH')
            if content_length:
                return int(content_length)
            
            # If no content-length header, try to get body size
            if hasattr(request, 'body'):
                return len(request.body)
                
            return 0
        except (ValueError, TypeError):
            return 0

    def _get_response_size(self, response):
        """
        Calculate the size of the outgoing response.
        """
        try:
            # Try to get content from response
            if hasattr(response, 'content'):
                return len(response.content)
            
            # For streaming responses
            if hasattr(response, 'streaming_content'):
                return sum(len(chunk) for chunk in response.streaming_content)
                
            return 0
        except (TypeError, AttributeError):
            return 0

    def _save_metric(self, **metric_data):
        """
        Save metric data to database safely.
        If saving fails, don't break the user's request.
        """
        try:
            Metric.objects.create(**metric_data)
        except Exception as e:
            # Log the error but don't crash the request
            logger.error(f"Failed to save performance metric: {e}")
            logger.error(f"Metric data: {metric_data}")
