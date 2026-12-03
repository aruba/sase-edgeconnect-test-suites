"""
REST API functions for vxoahostname

This module provides functions to interact with the Vxoahostname REST API endpoints.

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


def add_updates(nePk, hostname=None):
    """
    add/updates the gms hostname

    Endpoint: POST /hostname

    Parameters:
        nePk (string, required): The appliance's ne pk
        hostname (string, optional): The hostname you want to apply to the appliance

    Returns:
        Response data and status code
    """
    url = GmsRestURL.HOSTNAME
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if hostname is not None:
        data["hostname"] = hostname

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
