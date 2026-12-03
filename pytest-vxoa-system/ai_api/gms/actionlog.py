"""
REST API functions for actionlog

This module provides functions to interact with the Actionlog REST API endpoints.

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


def get_action_audit(startTime, endTime, logLevel, limit=None, appliance=None, username=None, format=None):
    """
    Get action/audit log entries.

    Endpoint: GET /action

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of milliseconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of milliseconds since EPOCH time indicating the ending time boundary of data time range
        limit (number, optional): Number of rows to fetch
        logLevel (number, required): 0=Debug, 1=Info, 2=Error
        appliance (string, optional): Appliance ID
        username (string, optional): Username
        format (string, optional): format=csv

    Returns:
        Response data and status code
    """
    url = GmsRestURL.ACTION_LIMITED
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if logLevel is not None:
        query_params.append(f"logLevel={logLevel}")
    if appliance is not None:
        query_params.append(f"appliance={appliance}")
    if username is not None:
        query_params.append(f"username={username}")
    if format is not None:
        query_params.append(f"format={format}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_cancel_action(key):
    """
    Cancel action guid key

    Endpoint: POST /action/cancel

    Parameters:
        key (string, required): action key (guid)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.ACTION_CANCEL
    query_params = []
    if key is not None:
        query_params.append(f"key={key}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_particular_action_using_guid_key_status(key):
    """
    Get status of a particular action using guid key

    Endpoint: GET /action/status

    Parameters:
        key (string, required): action key (guid)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.ACTION_STATUS
    query_params = []
    if key is not None:
        query_params.append(f"key={key}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_there_any(user):
    """
    Are there any overlay actions in progress

    Endpoint: GET /action/inProgress

    Parameters:
        user (string, required): user of the action

    Returns:
        Response data and status code
    """
    url = GmsRestURL.ACTION_INPROGRESS
    query_params = []
    if user is not None:
        query_params.append(f"user={user}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
