from typing import Any, Optional


class AppException(Exception):
    """Base exception for all application-level errors."""

    status_code: int = 500
    error_code: str = "INTERNAL_ERROR"
    detail: str = "An unexpected error occurred."

    def __init__(self, detail: Optional[str] = None, **kwargs: Any) -> None:
        self.detail = detail or self.__class__.detail
        self.extra = kwargs
        super().__init__(self.detail)


class NotFoundException(AppException):
    status_code = 404
    error_code = "NOT_FOUND"
    detail = "Resource not found."


class UnauthorizedException(AppException):
    status_code = 401
    error_code = "UNAUTHORIZED"
    detail = "Authentication required."


class ForbiddenException(AppException):
    status_code = 403
    error_code = "FORBIDDEN"
    detail = "You do not have permission to perform this action."


class ValidationException(AppException):
    status_code = 422
    error_code = "VALIDATION_ERROR"
    detail = "Validation failed."


class ConflictException(AppException):
    status_code = 409
    error_code = "CONFLICT"
    detail = "Resource already exists."


class BadRequestException(AppException):
    status_code = 400
    error_code = "BAD_REQUEST"
    detail = "Invalid request."


# ── Domain-specific exceptions ──────────────────────────────


class InterviewSessionNotFoundException(NotFoundException):
    error_code = "SESSION_NOT_FOUND"
    detail = "Interview session not found."


class InterviewSessionInvalidStateException(BadRequestException):
    error_code = "INVALID_SESSION_STATE"
    detail = "Operation not allowed in current session state."


class CandidateNotFoundException(NotFoundException):
    error_code = "CANDIDATE_NOT_FOUND"
    detail = "Candidate not found."


class JobPositionNotFoundException(NotFoundException):
    error_code = "POSITION_NOT_FOUND"
    detail = "Job position not found."


class QuestionNotFoundException(NotFoundException):
    error_code = "QUESTION_NOT_FOUND"
    detail = "Question not found."


class AssessmentNotFoundException(NotFoundException):
    error_code = "ASSESSMENT_NOT_FOUND"
    detail = "Assessment not found."


class ReportNotFoundException(NotFoundException):
    error_code = "REPORT_NOT_FOUND"
    detail = "Report not found."


class InvalidAnswerSubmissionException(BadRequestException):
    error_code = "INVALID_ANSWER_SUBMISSION"
    detail = "Answer submission is invalid for this session state."


class MLInferenceTimeoutException(AppException):
    status_code = 503
    error_code = "ML_TIMEOUT"
    detail = "ML inference timed out."


class MLInferenceException(AppException):
    status_code = 503
    error_code = "ML_ERROR"
    detail = "ML inference failed."


class ExternalServiceException(AppException):
    status_code = 503
    error_code = "EXTERNAL_SERVICE_ERROR"
    detail = "External service unavailable."
