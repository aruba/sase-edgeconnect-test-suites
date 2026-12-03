"""
REST API functions for debugstats

This module provides functions to interact with the Debugstats REST API endpoints.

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


def get_hikaricp_connection():
    """
    Fetch HikariCP connection pool statistics

    Endpoint: GET /stats/debugStats/orchestrator/hikariStats

    Expected Response Codes:
        200: Retrieves connection statistics for GMS_DB_POOL and GMS_DB_LONG_RUNNING_QUERY_POOL.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_DEBUGSTATS_ORCHESTRATOR_HIKARISTATS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_jvm_garbage():
    """
    Fetch JVM Garbage Collection statistics

    Endpoint: GET /stats/debugStats/orchestrator/gcStats

    Expected Response Codes:
        200: Retrieves the total number of garbage collections and total time spent in garbage collection.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_DEBUGSTATS_ORCHESTRATOR_GCSTATS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_mysql_jdbc():
    """
    Fetch MySQL JDBC statistics

    Endpoint: GET /stats/debugStats/orchestrator/jdbcStats

    Expected Response Codes:
        200: Retrieves database statistics such as the number of queries executed and MySQL uptime.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_DEBUGSTATS_ORCHESTRATOR_JDBCSTATS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_rest_request(startTime, endTime):
    """
    Fetch REST request count within a time range

    Endpoint: GET /stats/debugStats/orchestrator/requestStats

    Parameters:
        startTime (integer, required): Start time in milliseconds since epoch
        endTime (integer, required): End time in milliseconds since epoch

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_DEBUGSTATS_ORCHESTRATOR_REQUESTCOUNT
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_rest_request(startTime, endTime):
    """
    Fetch REST request count within a time range

    Endpoint: GET /stats/debugStats/orchestrator/requestStats

    Parameters:
        startTime (integer, required): Start time in milliseconds since epoch
        endTime (integer, required): End time in milliseconds since epoch

    Expected Response Codes:
        200: Fetch the count of REST requests associated with a specific username and IP address within a specified time range.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_DEBUGSTATS_ORCHESTRATOR_REQUESTSTATS
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response

