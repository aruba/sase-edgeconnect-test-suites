"""
REST API functions for overlaymanagerproperties

This module provides functions to interact with the Overlaymanagerproperties REST API endpoints.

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


def get_overlay_manager():
    """
    Get the overlay manager properties in the Orchestrator.

    Endpoint: GET /overlayManagerProperties

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_overlay_manager(autoReclassifyValues, enable, ipsecPresharedKey, pollingInterval, resetAllFlows, tunnelMode, isOrchestratorSetting=None, enableAutoSaveOnVXOA=None, enableTemplateApply=None, settings=None):
    """
    Set the overlay manager properties in the Orchestrator.

    Endpoint: POST /overlayManagerProperties

    Parameters:
        isOrchestratorSetting (boolean, optional): If false additional validation pretaining to the tunnel settings properties will be performed. This is a temp fix till API is properly segregated for tunnel and orchestrator setting
        autoReclassifyValues (integer, required): The integer value of auto reclassify,must be between 0 and 65535
        enable (boolean, required): Enable to resume the overlay work or disable to pause it
        enableAutoSaveOnVXOA (boolean, optional): When this flag is true, auto save changes on appliances in each overlay loop
        enableTemplateApply (boolean, optional): When this flag is true, auto apply templates to appliances in each overlay loop
        ipsecPresharedKey (string, required): The IPsec preshared key property
        pollingInterval (integer, required): How often to poll, in seconds, the value should not be less than 60.
        resetAllFlows (boolean, required): Whether to reset all flows
        settings (object, optional): Wan label-specific tunnel settings
        tunnelMode (string, required): The tunnel mode property

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS
    query_params = []
    if isOrchestratorSetting is not None:
        query_params.append(f"isOrchestratorSetting={isOrchestratorSetting}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if autoReclassifyValues is not None:
        data["autoReclassifyValues"] = autoReclassifyValues
    if enable is not None:
        data["enable"] = enable
    if enableAutoSaveOnVXOA is not None:
        data["enableAutoSaveOnVXOA"] = enableAutoSaveOnVXOA
    if enableTemplateApply is not None:
        data["enableTemplateApply"] = enableTemplateApply
    if ipsecPresharedKey is not None:
        data["ipsecPresharedKey"] = ipsecPresharedKey
    if pollingInterval is not None:
        data["pollingInterval"] = pollingInterval
    if resetAllFlows is not None:
        data["resetAllFlows"] = resetAllFlows
    if settings is not None:
        data["settings"] = settings
    if tunnelMode is not None:
        data["tunnelMode"] = tunnelMode

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_default_overlay():
    """
    Get the default overlay manager properties in the Orchestrator.

    Endpoint: GET /overlayManagerProperties/default

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.OVERLAYMANAGERPROPERTIES_DEFAULT
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response

