"""
Software Upgrade REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: softwareUpgrade

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - add_install_image: Install image
    - add_cancel_installing_image: Cancel installing image
    - get_current_software_versions_two: Get the current software versions of two partitions
    - set_next_root_partition: Set the next root partition
    - add_upgrade_software_and_reboot_not: Upgrade software and reboot or not
    - get_status_software_upgrade_progress: Get the status of software upgrade progress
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


def add_install_image(
    appliance: dict,
    download_option: str,
    install_option: str,
    options: Dict[str, Any],
) -> dict:
    """
    Install image
    
    Args:
        appliance: Appliance dict object with session
        download_option: Get image from local(local), Download image from remote (url)
        install_option: Only install(install_only), Install and switch partition(install_switch), Ins...
        options: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_install_image(appliance, download_option="example", install_option="example")
    """
    logger.debug(f"add_install_image(appliance={appliance})")
    
    url = RestURL.INSTALL
    
    payload = {
        "downloadOption": download_option,
        "installOption": install_option,
        "options": options,
    }
    
    return appliancePostBySp(url, payload, appliance)


def add_cancel_installing_image(
    appliance: dict,
) -> dict:
    """
    Cancel installing image
    
    
    Returns:
        dict: API response
    
    Example:
        >>> add_cancel_installing_image(appliance)
    """
    logger.debug(f"add_cancel_installing_image(appliance={appliance})")
    
    url = RestURL.INSTALL_CANCEL
    
    return appliancePostBySp(url, {}, appliance)


def get_current_software_versions_two(
    appliance: dict,
) -> dict:
    """
    Get the current software versions of two partitions
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_software_versions_two(appliance)
    """
    logger.debug(f"get_current_software_versions_two(appliance={appliance})")
    
    url = RestURL.SOFTWARE_VERSIONS
    
    return applianceGetBySp(url, appliance)


def set_next_root_partition(
    appliance: dict,
    partition_id: str,
) -> dict:
    """
    Set the next root partition
    
    Args:
        appliance: Appliance dict object with session
        partition_id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> set_next_root_partition(appliance, partition_id="value")
    """
    logger.debug(f"set_next_root_partition(appliance={appliance}, partition_id={partition_id})")
    
    url = RestURL.SWITCH_PARTITION_PARTITION_ID % (partition_id)
    
    return appliancePostBySp(url, {}, appliance)


def add_upgrade_software_and_reboot_not(
    appliance: dict,
    enable_reboot: str,
    image_url: str,
) -> dict:
    """
    Upgrade software and reboot or not
    
    Args:
        appliance: Appliance dict object with session
        enable_reboot: Whether the appliance reboot or not after upgrading
        image_url: Image file's url
    
    Returns:
        dict: API response
    
    Example:
        >>> add_upgrade_software_and_reboot_not(appliance, enable_reboot="example", image_url="example")
    """
    logger.debug(f"add_upgrade_software_and_reboot_not(appliance={appliance})")
    
    url = RestURL.UPGRADE_SOFTWARE
    
    payload = {
        "enable_reboot": enable_reboot,
        "image_url": image_url,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_status_software_upgrade_progress(
    appliance: dict,
) -> dict:
    """
    Get the status of software upgrade progress
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_status_software_upgrade_progress(appliance)
    """
    logger.debug(f"get_status_software_upgrade_progress(appliance={appliance})")
    
    url = RestURL.UPGRADE_SOFTWARE_STATUS
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_softwareUpgrade(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure softwareUpgrade with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_softwareUpgrade("<redacted-ip>", config)
    """
    logger.info(f"Configuring softwareUpgrade on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_softwareUpgrade is a template - customize for your use case")
    return {}

