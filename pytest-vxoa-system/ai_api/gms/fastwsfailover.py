"""
REST API functions for fastwsfailover

This module provides functions to interact with the Fastwsfailover REST API endpoints.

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


def get_active_websocket():
    """
    Get active WebSocket failover mode

    Endpoint: GET /fastWsFailover/mode/active

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.FASTWSFAILOVER_MODE_ACTIVE
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_websocket_failover(value=None):
    """
    Change WebSocket failover mode

    Endpoint: POST /fastWsFailover/mode/active

    Parameters:
        value (string, optional): Failover mode id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.FASTWSFAILOVER_MODE_ACTIVE
    data = {}
    if value is not None:
        data["value"] = value

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_all_websocket_failover():
    """
    Get all WebSocket failover modes

    Endpoint: GET /fastWsFailover/mode

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.FASTWSFAILOVER_MODEW
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_communication_details():
    """
    Get all communication details which are redirected to portal WebSocket because of unresponsive direct WebSocket

    Endpoint: GET /fastWsFailover/portalRedirection

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.FASTWSFAILOVER_PORTALREDIRECTION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_last_message():
    """
    Get last message received timestap per appliance

    Endpoint: GET /fastWsFailover/lastMessageReceived

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.FASTWSFAILOVER_LASTMESSAGERECEIVEDM
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_fast_websocket():
    """
    Get fast WebSocket failover mode per appliance; Here are definations: a -> Legacy Mode, b -> Slow Mode, c -> Normal Mode, d -> Aggressive Mode

    Endpoint: GET /fastWsFailover/failoverModeOnAppliance

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.FASTWSFAILOVER_FAILOVERMODEONAPPLIANCEM
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response

