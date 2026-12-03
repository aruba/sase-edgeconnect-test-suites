"""
REST API functions for applianceupgrade

This module provides functions to interact with the Applianceupgrade REST API endpoints.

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


def delete_ecos_image(imageFile):
    """
    Delete ECOS image

    Endpoint: DELETE /vxoaImages

    Parameters:
        imageFile (string, required): the file name of ECOS image to delete

    Returns:
        Response data and status code
    """
    url = GmsRestURL.VXOAIMAGES
    query_params = []
    if imageFile is not None:
        query_params.append(f"imageFile={imageFile}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def get_ecos_images():
    """
    Get ECOS images

    the return data contains a list of ECOS image object, an image object contains file name, version and build date time.

    Endpoint: GET /vxoaImages

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.VXOAIMAGES
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response

