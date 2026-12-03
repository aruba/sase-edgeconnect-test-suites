"""
REST API functions for scheduledpdfreports

This module provides functions to interact with the Scheduledpdfreports REST API endpoints.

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


def get_all_list_schedule(id=None):
    """
    Returns list of schedule reports

    Endpoint: GET /reports

    Parameters:
        id (number, optional): record id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.REPORTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
