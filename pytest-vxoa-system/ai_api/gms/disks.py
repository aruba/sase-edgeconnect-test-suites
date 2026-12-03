"""
Disks REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: disks

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_disks: Get disks information.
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


def get_disks(
) -> dict:
    """
    Get disks information.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.CONFIGREPORTDISK
    
    return getGmsRestSession(url)