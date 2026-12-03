"""
REST API functions for upgradeappliances

This module provides functions to interact with the Upgradeappliances REST API endpoints.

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


def add_upgrade_appliances(fromPortal, imageName, installOption, nePks, usingUrl, version):
    """
    Upgrade appliances with option

    Endpoint: POST /upgradeAppliances

    Parameters:
        fromPortal (boolean, required): The image is on portal or not
        imageName (string, required): The image name that will use to upgrade for the appliances.
        installOption (string, required): The install option. It include: install_only, install_switch and install_reboot.
        nePks (array, required): The nePk id of appliance.
        usingUrl (boolean, required): The image is specified in Provide URL edit box
        version (string, required): Version of software to upgrade to

    Returns:
        Response data and status code
    """
    url = GmsRestURL.UPGRADEAPPLIANCES
    data = {}
    if fromPortal is not None:
        data["fromPortal"] = fromPortal
    if imageName is not None:
        data["imageName"] = imageName
    if installOption is not None:
        data["installOption"] = installOption
    if nePks is not None:
        data["nePks"] = nePks
    if usingUrl is not None:
        data["usingUrl"] = usingUrl
    if version is not None:
        data["version"] = version

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_check_ecos(versions, nePks=None):
    """
    Check ECOS version compatibility for appliance upgrades through Portal

    Endpoint: POST /validateApplianceUpgrade

    Parameters:
        nePks (array, optional): A list of nePks to validate. If not provided, all appliances in the Orchestrator network are validated
        versions (array, required): ECOS versions available for upgrade

    Returns:
        Response data and status code
    """
    url = GmsRestURL.VALIDATEAPPLIANCEUPGRADE
    data = {}
    if nePks is not None:
        data["nePks"] = nePks
    if versions is not None:
        data["versions"] = versions

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
