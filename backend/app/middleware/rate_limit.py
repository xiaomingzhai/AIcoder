"""Rate limiting middleware."""
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request, HTTPException
from app.config import settings

limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["1000/hour"],
    storage_uri=settings.CELERY_BROKER_URL,  # Use Redis for rate limiting
)

# Rate limit configurations
RATE_LIMITS = {
    "auth": "10/minute",
    "upload": "20/hour",
    "ai_coding": "10/hour",
    "evaluation": "5/hour",
    "export": "10/hour",
    "default": "1000/hour",
}


def get_rate_limit_for_endpoint(endpoint: str) -> str:
    """Get rate limit string for an endpoint."""
    for key, limit in RATE_LIMITS.items():
        if key in endpoint.lower():
            return limit
    return RATE_LIMITS["default"]

