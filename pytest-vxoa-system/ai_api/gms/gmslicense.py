"""
REST API functions for gmslicense

This module provides functions to interact with the Gmslicense REST API endpoints.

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


def get_license_key():
    """
    Get current license key and information

    Endpoint: GET /gmsLicense

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSLICENSE
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_orchestrator_license(licenseKey):
    """
    Set Orchestrator license key

    Endpoint: POST /gmsLicense

    Parameters:
        licenseKey (string, required): new license key value

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSLICENSE
    data = {}
    if licenseKey is not None:
        data["licenseKey"] = licenseKey

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_validate_new(licenseKey):
    """
    Validate a new license key

    Endpoint: GET /gmsLicense/validation

    Parameters:
        licenseKey (string, required): License key to validate

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSLICENSE_VALIDATION
    query_params = []
    if licenseKey is not None:
        query_params.append(f"licenseKey={licenseKey}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_retrieves_memory():
    """
    Retrieves in-memory AAS licensing runtime stats

    Endpoint: GET /gmsLicense/aas/token/stats

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSLICENSE_AAS_TOKEN_STATS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_retrieves_license():
    """
    Retrieves current license usage for features that are enforced by AAS license tokens

    Endpoint: GET /gmsLicense/aas/token/usage

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSLICENSE_AAS_TOKEN_USAGE
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_retrieves_aas():
    """
    Retrieves AAS license limits (for display purposes only)

    Endpoint: GET /gmsLicense/aas/token/display

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSLICENSE_AAS_TOKEN_DISPLAY
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_determine_aas(value=None):
    """
    Determine the current AAS licensed feature capability based on the current configuration

    Endpoint: POST /gmsLicense/aas/token/validate

    Parameters:
        value (array, optional): Requested value for the AAS licensed feature

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSLICENSE_AAS_TOKEN_VALIDATE
    data = {}
    if value is not None:
        data["value"] = value

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_aas_license(site=None, networkRole=None, regionId=None):
    """
    AAS license logical hubs per region validation

    Endpoint: POST /gmsLicense/aas/token/validate/hub

    Parameters:
        site (string, optional)
        networkRole (integer, optional)
        regionId (integer, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSLICENSE_AAS_TOKEN_VALIDATE_HUB
    data = {}
    if site is not None:
        data["site"] = site
    if networkRole is not None:
        data["networkRole"] = networkRole
    if regionId is not None:
        data["regionId"] = regionId

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def validate_hub_license(nePk, site, networkRole, regionId):
    """
    Validate AAS license for a single logical hub with region information
    
    This is a convenience function that validates a single hub by constructing
    the proper request structure and calling add_aas_license.

    Endpoint: POST /gmsLicense/aas/token/validate/hub

    Parameters:
        nePk (string, required): Appliance network element primary key identifier
        site (string, required): Site name for the hub
        networkRole (integer, required): Network role identifier for the hub
        regionId (integer, required): Region identifier for the hub

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    
    Example:
        validate_hub_license("10001", "site-name", 1, 100)
    """
    hubMap = {
        nePk: {
            "site": site,
            "networkRole": networkRole,
            "regionId": regionId
        }
    }
    
    return add_aas_license(hubMap)

