"""
REST API functions for broadcastcli

This module provides functions to interact with the Broadcastcli REST API endpoints.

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


def add_broadcasts_cli(cmdList, nePks):
    """
    Broadcasts CLI commands to all the selected appliances

    Endpoint: POST /broadcastCli

    Parameters:
        cmdList (array, required): Commands to be executed in a list format
        nePks (array, required): List of Device key Ids assigned by Orchestrator, usually look like '0.NE'

    Returns:
        Response data and status code
    """
    url = GmsRestURL.BROADCASTCLI
    data = {}
    if cmdList is not None:
        data["cmdList"] = cmdList
    if nePks is not None:
        data["nePks"] = nePks

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
