"""
REST API functions for thirdpartylicenses

This module provides functions to interact with the Thirdpartylicenses REST API endpoints.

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


def get_all_gets_third(format=None):
    """
    Gets all third party licenses information

    Endpoint: GET /thirdPartyLicenses

    Parameters:
        format (string, optional): Type of the response format(currently it supports 'txt' only).

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYLICENSES
    query_params = []
    if format is not None:
        query_params.append(f"format={format}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
