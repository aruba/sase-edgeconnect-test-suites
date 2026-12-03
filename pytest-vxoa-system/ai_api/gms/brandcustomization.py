"""
REST API functions for brandcustomization

This module provides functions to interact with the Brandcustomization REST API endpoints.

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


def delete_text_brand():
    """
    Delete all text brand customization configurations

    Endpoint: DELETE /brandCustomization

    Expected Response Codes:
        200: OK
        204: No Content

    Returns:
        Response data and status code
    """
    url = GmsRestURL.BRANDCUSTOMIZATION
    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200, 204
    return response


def get_text_brand():
    """
    Get text brand customization configurations

    Endpoint: GET /brandCustomization

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.BRANDCUSTOMIZATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_new_text(footer=None):
    """
    Create new text brand customization configurations

    Endpoint: POST /brandCustomization

    Parameters:
        footer (object, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.BRANDCUSTOMIZATION
    data = {}
    if footer is not None:
        data["footer"] = footer

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def update_text_brand(footer=None):
    """
    Update text brand customization configurations

    Endpoint: PUT /brandCustomization

    Parameters:
        footer (object, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.BRANDCUSTOMIZATION
    data = {}
    if footer is not None:
        data["footer"] = footer

    response = putGmsRestSession(url, data)
    
    # Validate response
    return response
def get_all_file_names(metaData):
    """
    Return file names for all the uploaded images

    Endpoint: GET /brandCustomization/image

    Parameters:
        metaData (boolean, required): Sub-resource type

    Returns:
        Response data and status code
    """
    url = GmsRestURL.BRANDCUSTOMIZATION_IMAGE
    query_params = []
    if metaData is not None:
        query_params.append(f"metaData={metaData}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def delete_image_type(type):
    """
    Delete image for given type of brand customization and restore default

    Endpoint: DELETE /brandCustomization/image

    Parameters:
        type (string, required): The type of customization. e.g. 'backgroundImage'.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.BRANDCUSTOMIZATION_IMAGE
    query_params = []
    if type is not None:
        query_params.append(f"type={type}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def add_upload_image(type, qqfile, file_data):
    """
    Upload image for given type of brand customization

    Endpoint: POST /brandCustomization/image

    Parameters:
        type (string, required): The type of customization. e.g. 'backgroundImage'.
        qqfile (string, required): File name
        file_data (bytes, required): Binary file data (application/octet-stream)

    Expected Response Codes:
        200: OK

    Example:
        with open('logo.png', 'rb') as f:
            file_data = f.read()
        add_upload_image('backgroundImage', 'logo.png', file_data)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.BRANDCUSTOMIZATION_IMAGE
    query_params = []
    if type is not None:
        query_params.append(f"type={type}")
    if qqfile is not None:
        query_params.append(f"qqfile={qqfile}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, file_data)
    
    # Validate response
    return response
def update_image_type(type, qqfile, file_data):
    """
    Update image for given type of brand customization

    Endpoint: PUT /brandCustomization/image

    Parameters:
        type (string, required): The type of customization. e.g. 'backgroundImage'.
        qqfile (string, required): File name
        file_data (bytes, required): Binary file data (application/octet-stream)

    Expected Response Codes:
        200: OK
        204: No Content

    Example:
        with open('new_logo.png', 'rb') as f:
            file_data = f.read()
        update_image_type('backgroundImage', 'new_logo.png', file_data)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.BRANDCUSTOMIZATION_IMAGE
    query_params = []
    if type is not None:
        query_params.append(f"type={type}")
    if qqfile is not None:
        query_params.append(f"qqfile={qqfile}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = putGmsRestSession(url, file_data)
    
    # Validate response
    return response
