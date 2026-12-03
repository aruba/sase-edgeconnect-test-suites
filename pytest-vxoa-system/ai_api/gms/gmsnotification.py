"""
REST API functions for gmsnotification

This module provides functions to interact with the Gmsnotification REST API endpoints.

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


def delete_message_notification():
    """
    Remove the message of notification banner.

    Remove the message of notification banner.

    Endpoint: DELETE /notification

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.NOTIFICATION
    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_message_notification():
    """
    Get the message of notification banner.

    Get the message of notification banner.

    Endpoint: GET /notification

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.NOTIFICATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_update_message(author, message):
    """
    Add or update the message of notification banner.

    Endpoint: POST /notification

    Parameters:
        author (string, required): the user who wrote the message
        message (string, required): the message of notification

    Returns:
        Response data and status code
    """
    url = GmsRestURL.NOTIFICATION
    data = {}
    if author is not None:
        data["author"] = author
    if message is not None:
        data["message"] = message

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
