"""
EST Config REST API wrapper functions.

Manually created from Orchestrator (GMS) OpenAPI specification.
Tag: EST Config

EST (Enrollment over Secure Transport) server configuration for PKI certificate management.

Functions:
    Base API Functions:
    - get_est_server_config: Get EST server configuration
    - create_est_server_config: Create EST server configuration
    - update_est_server_config: Update EST server configuration
    - delete_est_server_config: Delete EST server configuration
    
    Helper Functions:
    - est_config_exists: Check if EST configuration exists
    - get_est_status: Get EST server status
"""

import logging
from typing import Optional, Dict, Any
from api.common.gmsrestsession import (
    getGmsRestSession,
    postGmsRestSession,
    putGmsRestSession,
    deleteGmsRestSession,
    GmsRestURL
)


logger = logging.getLogger(__name__)


def get_est_server_config(cached: bool = True) -> dict:
    """
    Get EST server configuration.
    
    Args:
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: EST server configuration
        
    Example:
        >>> from pytest_vxoa_systest.ai_api.gms import est_config
        >>> config = est_config.get_est_server_config()
        >>> print(f"EST Server enabled: {config.get('enabled')}")
    """
    logger.debug("get_est_server_config")
    url = f"{GmsRestURL.SECURITY_EST_SERVER}?cached={str(cached).lower()}"
    return getGmsRestSession(url)


def create_est_server_config(config: Dict[str, Any]) -> dict:
    """
    Create EST server configuration.
    
    Args:
        config: EST server configuration dictionary
    
    Returns:
        dict: Created configuration response
        
    Example:
        >>> config = {
        ...     "enabled": True,
        ...     "port": 8443,
        ...     "certificate": "cert_data"
        ... }
        >>> result = est_config.create_est_server_config(config)
    """
    logger.debug(f"create_est_server_config: {config}")
    return postGmsRestSession(GmsRestURL.SECURITY_EST_SERVER, config)


def update_est_server_config(config: Dict[str, Any]) -> dict:
    """
    Update EST server configuration.
    
    Args:
        config: EST server configuration dictionary with updates
    
    Returns:
        dict: Updated configuration response
        
    Example:
        >>> config = {"enabled": False}
        >>> result = est_config.update_est_server_config(config)
    """
    logger.debug(f"update_est_server_config: {config}")
    return putGmsRestSession(GmsRestURL.SECURITY_EST_SERVER, config)


def delete_est_server_config() -> dict:
    """
    Delete EST server configuration.
    
    Returns:
        dict: Deletion response
        
    Example:
        >>> result = est_config.delete_est_server_config()
    """
    logger.debug("delete_est_server_config")
    return deleteGmsRestSession(GmsRestURL.SECURITY_EST_SERVER)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================


def est_config_exists() -> bool:
    """
    Check if EST server configuration exists.
    
    Returns:
        bool: True if EST config exists, False otherwise
        
    Example:
        >>> if est_config.est_config_exists():
        ...     print("EST server is configured")
    """
    logger.debug("est_config_exists")
    try:
        config = get_est_server_config()
        return bool(config and config.get('enabled') is not None)
    except Exception as e:
        logger.warning(f"Failed to check EST config existence: {e}")
        return False


def get_est_status() -> Optional[Dict[str, Any]]:
    """
    Get EST server status information.
    
    Returns:
        dict: EST server status including enabled state, or None if not configured
        
    Example:
        >>> status = est_config.get_est_status()
        >>> if status and status.get('enabled'):
        ...     print("EST server is enabled")
    """
    logger.debug("get_est_status")
    try:
        config = get_est_server_config()
        if config:
            return {
                'enabled': config.get('enabled', False),
                'configured': True,
                'config': config
            }
        return None
    except Exception as e:
        logger.warning(f"Failed to get EST status: {e}")
        return None


def enable_est_server(config: Optional[Dict[str, Any]] = None) -> dict:
    """
    Enable EST server with optional configuration.
    
    Args:
        config: Optional EST server configuration. If None, enables with default settings
    
    Returns:
        dict: Updated configuration response
        
    Example:
        >>> result = est_config.enable_est_server({"port": 8443})
    """
    logger.debug(f"enable_est_server: {config}")
    
    if config is None:
        config = {}
    
    config['enabled'] = True
    
    if est_config_exists():
        return update_est_server_config(config)
    else:
        return create_est_server_config(config)


def disable_est_server() -> dict:
    """
    Disable EST server.
    
    Returns:
        dict: Updated configuration response
        
    Example:
        >>> result = est_config.disable_est_server()
    """
    logger.debug("disable_est_server")
    config = {'enabled': False}
    return update_est_server_config(config)
