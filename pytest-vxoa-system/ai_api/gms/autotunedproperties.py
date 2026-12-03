"""
REST API functions for autotunedproperties

This module provides functions to interact with the Autotunedproperties REST API endpoints.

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


def get_properties_have():
    """
    Get properties that have been auto-tuned by the orchestrator

    Endpoint: GET /autoTunedProperties

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.AUTOTUNEDPROPERTIEST
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response

