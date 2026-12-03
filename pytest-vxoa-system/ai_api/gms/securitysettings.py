"""
REST API functions for securitysettings

This module provides functions to interact with the Securitysettings REST API endpoints.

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


def get_advanced_security():
    """
    Returns advanced security settings

    Endpoint: GET /security/advancedSettings

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_SECURITY_SETTINGS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_configure_advanced(enforceBinaryCheck, enforceCSRFCheck, verifyOrchestratorCert, verifyPortalCert):
    """
    Configure advanced security settings

    Endpoint: POST /security/advancedSettings

    Parameters:
        enforceBinaryCheck (boolean, required): Enforce binary check while booting in all appliance
        enforceCSRFCheck (boolean, required): Enforce CSRF Token check on appliance and orchestrator
        verifyOrchestratorCert (boolean, required): Appliance to verify orchestrator cert
        verifyPortalCert (boolean, required): Appliance to verify HPE Aruba Networking EdgeConnect Cloud Portal cert

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_SECURITY_SETTINGS
    data = {}
    if enforceBinaryCheck is not None:
        data["enforceBinaryCheck"] = enforceBinaryCheck
    if enforceCSRFCheck is not None:
        data["enforceCSRFCheck"] = enforceCSRFCheck
    if verifyOrchestratorCert is not None:
        data["verifyOrchestratorCert"] = verifyOrchestratorCert
    if verifyPortalCert is not None:
        data["verifyPortalCert"] = verifyPortalCert

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_protection_profiles(nePk, cached):
    """
    Returns protection profiles

    Endpoint: GET /security/ddos/protectionProfiles/appliance

    Parameters:
        nePk (string, required): Appliance nePk
        cached (boolean, required): Get data from cache (true) or from appliance (false).

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SECURITY_DDOS_PROTECTIONPROFILES_APPLIANCE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
