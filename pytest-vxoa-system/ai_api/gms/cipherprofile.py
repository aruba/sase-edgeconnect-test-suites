"""
REST API functions for cipherprofile

This module provides functions to interact with the Cipherprofile REST API endpoints.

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


def get_all_cipher_profiles():
    """
    Get all the cipher profiles defined.

    Endpoint: GET /security/cipherProfile

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SECURITY_CIPHERPROFILE
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_cipher_profile(cipher_profile_config):
    """
    Update cipher profile

    Endpoint: PUT /security/cipherProfile

    Parameters:
        cipher_profile_config (dict, required): Cipher profile configuration with the following structure:
            {
                "id": integer (optional),
                "profile": string (optional) - Profile name,
                "active": boolean (optional),
                "editable": boolean (optional),
                "comments": string (optional),
                "tls": dict (optional) - TLS cipher configuration,
                "tunnel": dict (optional) - Tunnel cipher configuration:
                    {
                        "ike": {
                            "minPskLength": integer (8-64),
                            "authAlgorithms": [string],
                            "encryptionAlgorithms": [string],
                            "dhGroup": [string]
                        },
                        "ipsec": dict - IPSec configuration
                    },
                "ssh": dict (optional) - SSH cipher configuration:
                    {
                        "hmac": [string],
                        "encryption": [string],
                        "caSigningAlgorithms": [string],
                        "hostKeyAlgorithms": [string],
                        "publicKeyAlgorithms": [string],
                        "keyExchangeAlgorithms": [string]
                    }
            }

    Expected Response Codes:
        200: No response was specified

    Example:
        profile_config = {
            "profile": "Custom-Profile",
            "active": True,
            "tunnel": {
                "ike": {
                    "minPskLength": 16,
                    "authAlgorithms": ["SHA256", "SHA384"],
                    "encryptionAlgorithms": ["AES256"],
                    "dhGroup": ["14", "19"]
                }
            }
        }
        update_cipher_profile(profile_config)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SECURITY_CIPHERPROFILE
    response = putGmsRestSession(url, cipher_profile_config)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_cipher_profile(profileId):
    """
    Delete cipher profile

    Endpoint: DELETE /security/cipherProfile

    Parameters:
        profileId (integer, required): Profile Id to be deleted

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SECURITY_CIPHERPROFILE
    query_params = []
    if profileId is not None:
        query_params.append(f"profileId={profileId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def add_clone_cipher(profileId):
    """
    Clone an existing cipher profile and create a new one

    Endpoint: POST /security/cipherProfile/clone

    Parameters:
        profileId (integer, required): Profile Id to be cloned

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SECURITY_CIPHERPROFILE_CLONE
    query_params = []
    if profileId is not None:
        query_params.append(f"profileId={profileId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def add_activate_cipher(profileId):
    """
    Activate a cipher profile

    Endpoint: POST /security/cipherProfile/activate

    Parameters:
        profileId (integer, required): Profile Id to be activated

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SECURITY_CIPHERPROFILE_ACTIVATE
    query_params = []
    if profileId is not None:
        query_params.append(f"profileId={profileId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_details_about():
    """
    Show details about the active cipher profile

    Endpoint: GET /security/cipherProfile/activeProfile

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SECURITY_CIPHERPROFILE_ACTIVEPROFILE
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_validate_cipher(nePk, cipher_profile_config):
    """
    Validate Cipher profile against current settings.

    Endpoint: POST /security/cipherProfile/validate

    Parameters:
        nePk (string, required): Appliance NEPK value to be validated against. For orchestrator validation send gms in place of nepk.
        cipher_profile_config (dict, required): Cipher profile configuration to validate (see update_cipher_profile for structure)

    Example:
        profile_config = {
            "profile": "Test-Profile",
            "tunnel": {
                "ike": {
                    "minPskLength": 16,
                    "authAlgorithms": ["SHA256"]
                }
            }
        }
        update_validate_cipher("12345", profile_config)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SECURITY_CIPHERPROFILE_VALIDATE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, cipher_profile_config)
    
    # Validate response
    return response
def update_validate_cipher_gms(cipher_profile_config):
    """
    Validate Cipher profile against current settings.

    Endpoint: POST /security/cipherProfile/validate/gms

    Parameters:
        cipher_profile_config (dict, required): Cipher profile configuration to validate on GMS (see update_cipher_profile for structure)

    Expected Response Codes:
        200: No response was specified

    Example:
        profile_config = {
            "profile": "GMS-Profile",
            "ssh": {
                "hmac": ["hmac-sha2-256"],
                "encryption": ["aes256-ctr"]
            }
        }
        update_validate_cipher_gms(profile_config)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SECURITY_CIPHERPROFILE_VALIDATE_GMS
    response = postGmsRestSession(url, cipher_profile_config)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_default_supported():
    """
    Get the default supported cipher parameters

    Endpoint: GET /security/cipherProfile/defaultCipherParameters

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SECURITY_CIPHERPROFILE_DEFAULTCIPHERPARAMETERS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response

