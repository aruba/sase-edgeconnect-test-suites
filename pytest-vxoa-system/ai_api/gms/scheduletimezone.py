"""
REST API functions for scheduletimezone

This module provides functions to interact with the Scheduletimezone REST API endpoints.

Auto-generated from OpenAPI specification
"""

from typing import Optional, Dict, Any, Union
from api.common.gmsrestsession import (
    getGmsRestSession,
    postGmsRestSession,
    putGmsRestSession,
    deleteGmsRestSession,
    GmsRestURL
)
from api.common.http_exceptions import EnhancedHTTPException
import logging

logger = logging.getLogger(__name__)


def get_timezone_scheduled():
    """
    Returns the configured timezone for scheduled jobs and reports

    Endpoint: GET /gms/scheduleTimezone

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SCHED_TIMEZONE
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def updates_schedule(timezone):
    """
    Updates the schedule timezone used with for the scheduled jobs and reports.

    Endpoint: POST /gms/scheduleTimezone

    Parameters:
        timezone (string, required): Timezone identifier (e.g., "America/New_York", "Europe/London")

    Request Body Schema:
        Simple string value representing the timezone

    Example:
        updates_schedule("America/New_York")
        updates_schedule("Europe/London")
        updates_schedule("Asia/Tokyo")

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SCHED_TIMEZONE
    response = postGmsRestSession(url, timezone)
    
    # Validate response
    # Expected success codes: 200
    return response

