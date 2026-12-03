"""
Swagger Docs Config REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: swaggerDocsConfig

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_swagger_documentation: Get the configuration details of the swagger documentation.
"""

import logging
from typing import Optional, List, Dict, Any
from api.common.appliancerestsession import (
    RestURL,
    applianceGetBySp,
    appliancePostBySp,
    applianceRestDeleteBySp
)


logger = logging.getLogger(__name__)


def get_swagger_documentation(
    appliance: dict,
) -> dict:
    """
    Get the configuration details of the swagger documentation.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_swagger_documentation(appliance)
    """
    logger.debug(f"get_swagger_documentation(appliance={appliance})")
    
    url = RestURL.SWAGGER_DOCS_CONFIG
    
    return applianceGetBySp(url, appliance)