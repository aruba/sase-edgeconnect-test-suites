"""
REST API functions for appliancewizard

This module provides functions to interact with the Appliancewizard REST API endpoints.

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


def get_handle_currently(nePk=None):
    """
    Get the handle for the currently applying wizard.

    Endpoint: GET /gms/applianceWizard/apply

    Parameters:
        nePk (string, optional): The nePk of the appliance

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_APPLIANCEWIZARD_APPLY_ID
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_applies_wizard(nePk, preConfigId=None, wizardData=None):
    """
    Applies the wizard to an appliance in the background

    Endpoint: POST /gms/applianceWizard/apply

    Parameters:
        nePk (string, required): The nePk of the appliance
        preConfigId (string, optional): Pre configuration id
        wizardData (object, optional): Data for all the steps in the wizard

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_APPLIANCEWIZARD_APPLY_ID
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if preConfigId is not None:
        data["preConfigId"] = preConfigId
    if wizardData is not None:
        data["wizardData"] = wizardData

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
