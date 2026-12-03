"""
REST API functions for gmstreeconfig

This module provides functions to interact with the Gmstreeconfig REST API endpoints.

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


def gmstreeconfigbyget1001():
    """
    Endpoint: GET /gms/treeConfig

    Expected Response Codes:
        200: Fetches the user's tree display configuration settings. This includes preferences for sorting, grouping, which parameters to display (e.g., IP address, platform icons), and counts for groups and statuses, allowing customization of the tree view layout.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_TREECONFIG
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_user_s(tree_config):
    """
    Update the user's tree view configuration Settings, including sorting, grouping, visible parameters, and counts.

    Endpoint: POST /gms/treeConfig

    Parameters:
        tree_config (dict, required): GMSTreeConfigGet object - Object with username as key, containing:
            {
                "<username>": {
                    "showAppliances": string - "1" = flat tree view, "2" = nested tree view,
                    "defaultOrganize": string - "1" = group by Regions, "2" = group by Group,
                    "sort": string - "1" = sort by IP numbers, "2" = sort by hostname,
                    "showIP": boolean (optional) - Show IP address flag,
                    "showPlatformIcons": boolean (optional) - Show platform icons flag,
                    "showGroupCounts": boolean (optional) - Show group counts flag,
                    "showStatusCounts": boolean (optional) - Show status counts flag
                }
            }

    Expected Response Codes:
        201: No response was specified

    Example:
        config = {
            "admin": {
                "showAppliances": "2",
                "defaultOrganize": "1",
                "sort": "2",
                "showIP": True,
                "showPlatformIcons": True
            }
        }
        update_user_s(config)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_TREECONFIG
    response = postGmsRestSession(url, tree_config)
    
    # Validate response
    # Expected success codes: 201
    return response

