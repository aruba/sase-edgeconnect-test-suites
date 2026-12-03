"""
Pki REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: pki

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_end_entity_profiles: Get end entity profiles
    - update_end_entity_profile: Update end entity profile
    - update_est_server_profile: Update Est server profile
    - get_est_profiles: Get est profiles
    - delete_manual_est_profile: manual est profile.
    - get_end_entity_csr: Get the end entity csr
    - add_manual_csr_generation: manual csr generation.
    - delete_manual_csr_deletion: manual csr deletion.
    - get_end_entity_certificate: Get the end entity certificate
    - get_end_entity_profile: Get end entity profile
    - delete_end_entity_profile: delete end entity profile
    - add_upload_end_entity_certificate: Upload end entity certificate
    - update_global_end_entity_profile: Update global end entity profile
    - delete_multiple_globalEndEntityProfiles: delete global end entity profile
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


def get_end_entity_profiles(
    appliance: dict,
) -> dict:
    """
    Get end entity profiles
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_end_entity_profiles(appliance)
    """
    logger.debug(f"get_end_entity_profiles(appliance={appliance})")
    
    url = RestURL.END_ENTITY_PROFILES
    
    return applianceGetBySp(url, appliance)


def update_end_entity_profile(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Update end entity profile
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> update_end_entity_profile(appliance)
    """
    logger.debug(f"update_end_entity_profile(appliance={appliance})")
    
    url = RestURL.END_ENTITY_PROFILES
    
    
    return appliancePostBySp(url, data, appliance)


def update_est_server_profile(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Update Est server profile
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> update_est_server_profile(appliance)
    """
    logger.debug(f"update_est_server_profile(appliance={appliance})")
    
    url = RestURL.EST_SERVER_PROFILE
    
    
    return appliancePostBySp(url, data, appliance)


def get_est_profiles(
    appliance: dict,
) -> dict:
    """
    Get est profiles
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_est_profiles(appliance)
    """
    logger.debug(f"get_est_profiles(appliance={appliance})")
    
    url = RestURL.EST_SERVER_PROFILES
    
    return applianceGetBySp(url, appliance)


def delete_manual_est_profile(
    appliance: dict,
    name: str,
) -> dict:
    """
    manual est profile.
    
    Args:
        appliance: Appliance dict object with session
        name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_manual_est_profile(appliance, name="value")
    """
    logger.debug(f"delete_manual_est_profile(appliance={appliance}, name={name})")
    
    url = RestURL.EST_SERVER_PROFILE_NAME % (name)
    
    return applianceRestDeleteBySp(url, appliance)


def get_end_entity_csr(
    appliance: dict,
    label: str,
) -> dict:
    """
    Get the end entity csr
    
    Args:
        appliance: Appliance dict object with session
        label: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_end_entity_csr(appliance, label="value")
    """
    logger.debug(f"get_end_entity_csr(appliance={appliance}, label={label})")
    
    url = RestURL.END_ENTITY_PROFILE_CSR_LABEL % (label)
    
    return applianceGetBySp(url, appliance)


def add_manual_csr_generation(
    appliance: dict,
    label: str,
) -> dict:
    """
    manual csr generation.
    
    Args:
        appliance: Appliance dict object with session
        label: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> add_manual_csr_generation(appliance, label="value")
    """
    logger.debug(f"add_manual_csr_generation(appliance={appliance}, label={label})")
    
    url = RestURL.END_ENTITY_PROFILE_CSR_LABEL % (label)
    
    return appliancePostBySp(url, {}, appliance)


def delete_manual_csr_deletion(
    appliance: dict,
    label: str,
) -> dict:
    """
    manual csr deletion.
    
    Args:
        appliance: Appliance dict object with session
        label: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_manual_csr_deletion(appliance, label="value")
    """
    logger.debug(f"delete_manual_csr_deletion(appliance={appliance}, label={label})")
    
    url = RestURL.END_ENTITY_PROFILE_CSR_LABEL % (label)
    
    return applianceRestDeleteBySp(url, appliance)


def get_end_entity_certificate(
    appliance: dict,
    label: str,
) -> dict:
    """
    Get the end entity certificate
    
    Args:
        appliance: Appliance dict object with session
        label: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_end_entity_certificate(appliance, label="value")
    """
    logger.debug(f"get_end_entity_certificate(appliance={appliance}, label={label})")
    
    url = RestURL.END_ENTITY_PROFILE_CERTIFICATE_LABEL % (label)
    
    return applianceGetBySp(url, appliance)


def get_end_entity_profile(
    appliance: dict,
    label: str,
) -> dict:
    """
    Get end entity profile
    
    Args:
        appliance: Appliance dict object with session
        label: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_end_entity_profile(appliance, label="value")
    """
    logger.debug(f"get_end_entity_profile(appliance={appliance}, label={label})")
    
    url = RestURL.END_ENTITY_PROFILE_LABEL % (label)
    
    return applianceGetBySp(url, appliance)


def delete_end_entity_profile(
    appliance: dict,
    label: str,
) -> dict:
    """
    delete end entity profile
    
    Args:
        appliance: Appliance dict object with session
        label: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_end_entity_profile(appliance, label="value")
    """
    logger.debug(f"delete_end_entity_profile(appliance={appliance}, label={label})")
    
    url = RestURL.END_ENTITY_PROFILE_LABEL % (label)
    
    return applianceRestDeleteBySp(url, appliance)


def add_upload_end_entity_certificate(
    appliance: dict,
    label: str = "",
    data: str = "",
) -> dict:
    """
    Upload end entity certificate
    
    Args:
        appliance: Appliance dict object with session
        label: End entity label
        data: certificate data
    
    Returns:
        dict: API response
    
    Example:
        >>> add_upload_end_entity_certificate(appliance)
    """
    logger.debug(f"add_upload_end_entity_certificate(appliance={appliance})")
    
    url = RestURL.END_ENTITY_PROFILE_UPLOAD_END_ENTITY_CERT
    
    payload = {
        "label": label,
        "data": data,
    }
    
    return appliancePostBySp(url, payload, appliance)


def update_global_end_entity_profile(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Update global end entity profile
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> update_global_end_entity_profile(appliance)
    """
    logger.debug(f"update_global_end_entity_profile(appliance={appliance})")
    
    url = RestURL.GLOBAL_END_ENTITY_PROFILES
    
    
    return appliancePostBySp(url, data, appliance)


def delete_multiple_globalEndEntityProfiles(
    appliance: dict,
    end_entity_labels: Optional[List[Any]] = None,
) -> dict:
    """
    delete global end entity profile
    
    Args:
        appliance: Appliance dict object with session
        end_entity_labels: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_multiple_globalEndEntityProfiles(appliance)
    """
    logger.debug(f"delete_multiple_globalEndEntityProfiles(appliance={appliance})")
    
    url = RestURL.GLOBAL_END_ENTITY_PROFILES_DELETE_MULTIPLE
    
    payload = {
        "endEntityLabels": end_entity_labels,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_pki(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure pki with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_pki("<redacted-ip>", config)
    """
    logger.info(f"Configuring pki on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_pki is a template - customize for your use case")
    return {}

