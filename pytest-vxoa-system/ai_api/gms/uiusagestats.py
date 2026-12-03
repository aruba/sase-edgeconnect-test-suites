"""
REST API functions for uiusagestats

This module provides functions to interact with the Uiusagestats REST API endpoints.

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


def add_usage_count(uiName):
    """
    Add usage count for one UI feature

    Endpoint: POST /uiUsageStats

    Parameters:
        uiName (string, required): The title of the dialogue or the name of the tab used

    Returns:
        Response data and status code
    """
    url = GmsRestURL.UIUSAGESTATS
    query_params = []
    if uiName is not None:
        query_params.append(f"uiName={uiName}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
