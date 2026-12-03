"""
REST API functions for customcerts

This module provides functions to interact with the Customcerts REST API endpoints.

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


def get_all_list_custom():
    """
    Get list of all custom CA certificates

    Endpoint: GET /customCert

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.ADD_CUSTOM_CA_CERT_STORE
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_new_update(cert_config):
    """
    Add new or update existing custom CA certificate

    Endpoint: POST /customCert

    Parameters:
        cert_config (dict, required): Custom certificate configuration:
            {
                "alias": string (optional) - Certificate alias,
                "expiration": string (required) - Expiration date,
                "issuedTo": string (optional) - Issued to,
                "issuer": string (required) - Certificate issuer,
                "key": string (required) - The CA Certificate content,
                "lastUpdatedTimestamp": string (optional) - Last updated timestamp
            }

    Expected Response Codes:
        200: No response was specified

    Example:
        cert_config = {
            "alias": "my-ca-cert",
            "expiration": "2025-12-31",
            "issuer": "My Custom CA",
            "key": "-----BEGIN CERTIFICATE-----\nMIID...\n-----END CERTIFICATE-----"
        }
        add_new_update(cert_config)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.ADD_CUSTOM_CA_CERT_STORE
    response = postGmsRestSession(url, cert_config)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_custom_ca(id):
    """
    Delete custom CA certificate

    Endpoint: DELETE /customCert

    Parameters:
        id (string, required): Custom Cert ID

    Returns:
        Response data and status code
    """
    url = GmsRestURL.ADD_CUSTOM_CA_CERT_STORE
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def add_checks_whether(custom):
    """
    Checks whether appliances can connect to Portal and Orchestrator using the default or custom CA certificates

    Endpoint: POST /customCert/orchestratorConnectivity

    Parameters:
        custom (boolean, required): Whether to check connectivity using custom CA certificates (true) or the default trust store (false)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CUSTOMCERT_APPLIANCECONNECTIVITY
    query_params = []
    if custom is not None:
        query_params.append(f"custom={custom}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def is_enabled():
    """
    Returns whether or not Orchestrator is currently using custom CA certificate trust store

    Endpoint: GET /customCert/enable

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CUSTOM_TRUST_ENABLE
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def set_enable(enable):
    """
    Enable or disable custom CA certificate trust store

    Endpoint: POST /customCert/enable

    Parameters:
        enable (bool, required): True to enable custom CA certificate trust store, False to disable

    Expected Response Codes:
        200: No response was specified

    Example:
        set_enable(True)  # Enable custom CA trust store
        set_enable(False)  # Disable custom CA trust store

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CUSTOM_TRUST_ENABLE
    response = postGmsRestSession(url, enable)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_checks_whether(custom):
    """
    Checks whether Orchestrator can connect to Portal using the default or custom CA certificates

    Endpoint: POST /customCert/orchestratorConnectivity

    Parameters:
        custom (boolean, required): Whether to check connectivity using custom CA certificates (true) or the default trust store (false)

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CUSTOMCERT_ORCHESTRATORCONNECTIVITY
    query_params = []
    if custom is not None:
        query_params.append(f"custom={custom}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def add_verify_custom():
    """
    Verify the custom CA certificate

    Endpoint: POST /customCert/verify

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CUSTOMCERT_VERIFY
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_list_default():
    """
    Get list of all default CA certificates

    Endpoint: GET /customCert/caCertsFromDefaultTrustStore

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DEFAULT_CA_CERTS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response

