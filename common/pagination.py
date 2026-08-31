from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from rest_framework.pagination import PageNumberPagination


class StandardResultsSetPagination(PageNumberPagination):
    """Consistent, bounded pagination for all list endpoints."""
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100

def custom_api_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        custom_data = {
            "success": False,
            "status_code": response.status_code,
            "errors": response.data,
            "error_type": exc.__class__.__name__
        }
        response.data = custom_data
    return response
