"""
REST API functions for dnsinfo

This module provides functions to interact with the Dnsinfo REST API endpoints.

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


def get_domain_name(ip, startTime, endTime):
    """
    Get domain name by IP address from dns stats table

    Endpoint: GET /stats/dnsInfo

    Parameters:
        ip (string, required): IP address to get dns name.
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_DNSINFO
    query_params = []
    if ip is not None:
        query_params.append(f"ip={ip}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
