from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    # Convert Django's built-in ValidationError into a clean 400 response
    if isinstance(exc, DjangoValidationError):
        exc = APIException(detail=exc.messages)
        exc.status_code = status.HTTP_400_BAD_REQUEST

    response = exception_handler(exc, context)

    if response is None:
        return None

    status_code = response.status_code
    error_titles = {
        400: "Validation Error",
        401: "Authentication Failed",
        403: "Permission Denied",
        404: "Resource Not Found",
        405: "Method Not Allowed",
    }

    # Normalize payload into a consistent envelope
    if isinstance(response.data, dict) and "detail" in response.data and len(response.data) == 1:
        message = str(response.data["detail"])
        errors = None
    else:
        message = "Please fix the errors below and try again."
        errors = response.data

    formatted = {
        "success": False,
        "status_code": status_code,
        "error": error_titles.get(status_code, "Request Error"),
        "message": message,
    }
    if errors is not None:
        formatted["errors"] = errors

    response.data = formatted
    return response
