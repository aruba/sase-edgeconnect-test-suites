"""
REST API functions for rmawizard

This module provides functions to interact with the Rmawizard REST API endpoints.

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


def add_applies_rma(nePk, backup=None, discoveredAppliance=None, existingAppliance=None, selectedImage=None):
    """
    Applies the RMA wizard

    Endpoint: POST /rmaWizard

    Parameters:
        nePk (string, required): The nePk of the appliance to be replaced
        backup (object, optional): Optional backup selection. Backup is required for downgrades, however.
        discoveredAppliance (object, optional): Representation of the discovered appliance that will replace the existing appliance.
        existingAppliance (object, optional): Representation of existing appliance to be replaced.
        selectedImage (object, optional): Representation of intended software version to upgrade or downgrade to. If using cloud orchestrator, use keys 'version' and 'imageId' instead of keys with prefix 'NxImage'

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RMAWIZARD
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if backup is not None:
        data["backup"] = backup
    if discoveredAppliance is not None:
        data["discoveredAppliance"] = discoveredAppliance
    if existingAppliance is not None:
        data["existingAppliance"] = existingAppliance
    if selectedImage is not None:
        data["selectedImage"] = selectedImage

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def post_rmaWizard_checkInterfaceMapping(nePk, interfaceMapping):
    """
    Check if the interface mapping is valid

    Endpoint: POST /rmaWizard/checkInterfaceMapping

    Parameters:
        nePk (string, required): 
        interfaceMapping (object, required): 

    Expected Response Codes:
        200: 

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RMAWIZARD_CHECKINTERFACEMAPPING
    data = {}
    if nePk is not None:
        data["nePk"] = nePk
    if interfaceMapping is not None:
        data["interfaceMapping"] = interfaceMapping

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response

