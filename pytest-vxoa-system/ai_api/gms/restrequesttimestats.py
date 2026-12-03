"""
REST API functions for restrequesttimestats

This module provides functions to interact with the Restrequesttimestats REST API endpoints.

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


def get_summary_time(nePk, resource, portalWS, timedout, from, to):
    """
    Returns summary of time used info of rest requests sent to appliances

    Endpoint: GET /restRequestTimeStats/summary

    Parameters:
        nePk (string, required): nePk of the appliance, 'all' means all appliances
        resource (string, required): Base resource of the appliance to sent to, 'all' means all resources
        portalWS (boolean, required): Through what WebSocket the requests were sent, true -- portal WebSocket, false -- direct WebSocket
        timedout (boolean, required): Whether the requests timedout
        from (integer, required): The minimum epoch time when the requests were sent
        to (integer, required): The maximum epoch time when the requests were sent, 0 stands for till now

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RESTREQUESTTIMESTATS_SUMMARY
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if resource is not None:
        query_params.append(f"resource={resource}")
    if portalWS is not None:
        query_params.append(f"portalWS={portalWS}")
    if timedout is not None:
        query_params.append(f"timedout={timedout}")
    if from is not None:
        query_params.append(f"from={from}")
    if to is not None:
        query_params.append(f"to={to}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_all_time_used(nePk, resource, portalWS, method, from, to):
    """
    The time used details of all rest requests sent to an appliance's specific resource through portal WebSocket or WebSocket

    Endpoint: GET /restRequestTimeStats

    Parameters:
        nePk (string, required): nePk of the appliance
        resource (string, required): Base resource of the appliance to sent to, for example /webconfig should just be typed webconfig here
        portalWS (boolean, required): Through what WebSocket this request was sent, true -- portal WebSocket, false -- direct WebSocket
        method (string, required): The request method
        from (integer, required): The minimum epoch time when the requests were sent
        to (integer, required): The maximum epoch time when the requests were sent, 0 stands for till now

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RESTREQUESTTIMESTATS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if resource is not None:
        query_params.append(f"resource={resource}")
    if portalWS is not None:
        query_params.append(f"portalWS={portalWS}")
    if method is not None:
        query_params.append(f"method={method}")
    if from is not None:
        query_params.append(f"from={from}")
    if to is not None:
        query_params.append(f"to={to}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
