class MeetMindError(Exception):
    """Base exception for MeetMind application errors."""

    def __init__(
        self,
        message: str,
        code: str,
        status_code: int = 400,
    ) -> None:
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(message)


class ResourceNotFoundError(MeetMindError):
    """Raised when a requested resource does not exist."""

    def __init__(self, resource: str = "Resource") -> None:
        super().__init__(
            message=f"{resource} not found.",
            code="RESOURCE_NOT_FOUND",
            status_code=404,
        )