"""
REST API functions for appsystemstateinfo

This module provides functions to interact with the Appsystemstateinfo REST API endpoints.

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


def get_appliance_system(nePk=None, cached=None, discoveredId=None, url=None):
    """
    Get Appliance System State Information

    Endpoint: GET /systemInfo

    Parameters:
        nePk (string, optional): nePk is the device key assigned by Orchestrator, usually look like '0.NE'. This parameter is incompatible with url and discoveredId. 
        cached (boolean, optional): Get data from cache (true) or from appliance (false). If the parameter is not passed, then the default value as true will be considered.
        discoveredId (string, optional): Discovered appliance ID that preconfig was last applied to (the id of appliances in the discovered tab are different than when the appliance is approved). This is not compatible with neId. If the discoveredId is passed then the url for the appliance becomes a required parameter.
        url (string, optional): The API url part behind 'rest/json/' of the appliance. This is not compatible with neId. If the url is passed then the discoveredId for the appliance becomes a required parameter.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SYSTEMINFO
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cached is not None:
        query_params.append(f"cached={cached}")
    if discoveredId is not None:
        query_params.append(f"discoveredId={discoveredId}")
    if url is not None:
        query_params.append(f"url={url}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
