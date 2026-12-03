"""
REST API functions for ipobjects

This module provides functions to interact with the Ipobjects REST API endpoints.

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


def add_upload_csv(csv_file_data):
    """
    Upload a CSV file for bulk upload. The API returns the status and a list of groups that got imported.

    Use this to import address groups in bulk

    Endpoint: POST /ipObjects/addressGroup/bulkUpload

    Parameters:
        csv_file_data (bytes, required): Binary CSV file data (application/octet-stream)

    Expected Response Codes:
        200: No response was specified

    Example:
        with open('address_groups.csv', 'rb') as f:
            csv_data = f.read()
        add_upload_csv(csv_data)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.IPOBJECTS_ADDRESSGROUP_BULKUPLOAD
    response = postGmsRestSession(url, csv_file_data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_trigger_immediate():
    """
    trigger an immediate merge of address groups

    Use this to trigger an immediate merge of all address groups in the DB.

    Endpoint: POST /ipObjects/addressGroup/merge

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.IPOBJECTS_ADDRESSGROUP_MERGE
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_removes_acl(name):
    """
    Removes an ACL group object

    Endpoint: DELETE /ipObjects/addressGroup

    Parameters:
        name (string, required)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_ADDRESS_GROUP_POST
    query_params = []
    if name is not None:
        query_params.append(f"name={name}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def get_acl_group(name=None):
    """
    return ACL group object

    Endpoint: GET /ipObjects/addressGroup

    Parameters:
        name (string, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_ADDRESS_GROUP_POST
    query_params = []
    if name is not None:
        query_params.append(f"name={name}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_create_replace(address_group):
    """
    Create/Replace an ACL address group object

    Use this API to create or replace an address group object

    Endpoint: POST /ipObjects/addressGroup

    Parameters:
        address_group (dict, required): addressGroup object with:
            {
                "name": string (required) - ACL group name,
                "type": string (required) - Type of this ACL group object, should be set as "AG",
                "rules": array (required) - An array of address group rules with:
                    [
                        {
                            "comment": string (required) - A user defined description for this rule,
                            "excludedIPs": [string] (optional) - List of excluded IPs, range of IPs etc.,
                            "includedGroups": [string] (optional) - List of included groups,
                            "includedIPs": [string] (optional) - List of included IPs, range of IPs etc.
                        }
                    ]
            }

    Expected Response Codes:
        200: No response was specified

    Example:
        group = {
            "name": "Office-Networks",
            "type": "AG",
            "rules": [
                {
                    "comment": "Main office subnet",
                    "includedIPs": ["<redacted-ip>/24", "<redacted-ip>/8"],
                    "excludedIPs": ["<redacted-ip>"]
                }
            ]
        }
        add_create_replace(group)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_ADDRESS_GROUP_POST
    response = postGmsRestSession(url, address_group)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_replace_acl():
    """
    Replace an ACL address group object

    Use this API to replace an address group object

    Endpoint: PUT /ipObjects/addressGroup

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_ADDRESS_GROUP_POST
    response = putGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_1_returns(name=None):
    """
    (1) Returns all ACL service group objects (2) Returns an ACL service group object

    Endpoint: GET /ipObjects/serviceGroup

    Parameters:
        name (string, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_SERVICE_GROUP_POST
    query_params = []
    if name is not None:
        query_params.append(f"name={name}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_create_replace():
    """
    Create/Replace an ACL service group object

    Use this API to create/replace a service group object

    Endpoint: POST /ipObjects/serviceGroup

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_SERVICE_GROUP_POST
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def update_replace_acl():
    """
    Replace an ACL service group object

    Use this API to replace a service group object

    Endpoint: PUT /ipObjects/serviceGroup

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_SERVICE_GROUP_POST
    response = putGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_acl_service(name):
    """
    Delete an ACL service group object

    Endpoint: DELETE /ipObjects/serviceGroup

    Parameters:
        name (string, required)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_SERVICE_GROUP_POST
    query_params = []
    if name is not None:
        query_params.append(f"name={name}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def add_upload_csv():
    """
    Upload a CSV file for bulk upload. The API returns the status and a list of groups that got imported.

    Use this to import service groups in bulk

    Endpoint: POST /ipObjects/serviceGroup/bulkUpload

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.IPOBJECTS_SERVICEGROUP_BULKUPLOAD
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def send_trigger_immediate():
    """
    trigger an immediate merge of service groups

    Use this to trigger an immediate merge of all service groups in the DB.

    Endpoint: POST /ipObjects/serviceGroup/merge

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.IPOBJECTS_SERVICEGROUP_MERGE
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_estimate_memory(type):
    """
    Get an estimate of the memory that would be consumed by the configuration type.

    Endpoint: GET /ipObjects/memoryConsumed

    Parameters:
        type (string, required): Configuration type

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_ADDRESS_GROUP_MEMORY_CONSUMED_GET
    query_params = []
    if type is not None:
        query_params.append(f"type={type}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
