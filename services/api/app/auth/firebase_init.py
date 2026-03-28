import firebase_admin
from firebase_admin import credentials

from app.config import settings

_initialized = False


def init_firebase() -> None:
    """Initialize Firebase Admin SDK. Safe to call multiple times."""
    global _initialized  # noqa: PLW0603
    if _initialized:
        return

    if settings.firebase_credentials_path:
        cred = credentials.Certificate(settings.firebase_credentials_path)
        firebase_admin.initialize_app(cred, {"projectId": settings.gcp_project_id})
    elif settings.gcp_project_id:
        # Use Application Default Credentials (e.g., on Cloud Run)
        firebase_admin.initialize_app(options={"projectId": settings.gcp_project_id})
    else:
        # Local dev without credentials — Firebase calls will fail gracefully
        firebase_admin.initialize_app()

    _initialized = True
