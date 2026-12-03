"""
REST API functions for dbpartition

This module provides functions to interact with the Dbpartition REST API endpoints.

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


def gets_orchestrator(table=None, partition=None):
    """
    Gets Orchestrator database partition details

    Endpoint: GET /dbPartition/info

    Parameters:
        table (string, optional): Name of the table
        partition (string, optional): Name of the partition

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DBPARTITION_INFO
    query_params = []
    if table is not None:
        query_params.append(f"table={table}")
    if partition is not None:
        query_params.append(f"partition={partition}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def deletes_table(table, partition):
    """
    Deletes the table's partition

    Delete default & current partition cannot be deleted

    Endpoint: DELETE /dbPartition

    Parameters:
        table (string, required): Name of the table
        partition (string, required): Name of the partition

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DBPARTITION
    query_params = []
    if table is not None:
        query_params.append(f"table={table}")
    if partition is not None:
        query_params.append(f"partition={partition}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response

