"""
Banners REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: banners

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - list_banner_messages_each_appliance:  Lists the banner messages on each appliance
"""

import logging
from typing import Optional, List, Dict, Any
from api.common.gmsrestsession import (
    getGmsRestSession,
    postGmsRestSession,
    putGmsRestSession,
    deleteGmsRestSession,
    GmsRestURL
)


logger = logging.getLogger(__name__)


def list_banner_messages_each_appliance(
) -> dict:
    """
     Lists the banner messages on each appliance
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.BANNERS
    
    return getGmsRestSession(url)