"""
Orchestrator High Availability REST API wrapper functions.

Manually created from Orchestrator (GMS) OpenAPI specification.
Tag: Orchestrator High Availability

High availability configuration and management for GMS Orchestrator instances.

Functions:
    Base API Functions:
    - get_ha_info: Get HA cluster information
    - get_ha_notification_config: Get HA notification configuration
    - update_ha_notification_config: Update HA notification configuration
    - get_ha_instances: Get HA instances list
    - update_ha_instances: Update HA instances
    - delete_orch_instance: Delete orchestrator instance
    - set_primary_instance: Set primary orchestrator instance
    - get_primary_status: Get primary instance HTTP status
    - configure_ha_reachability: Configure HA cluster reachability
    - get_ha_reachability: Get HA cluster reachability configuration
    
    Helper Functions:
    - is_ha_enabled: Check if HA is enabled
    - get_primary_instance: Get primary instance details
    - get_standby_instances: Get standby instances list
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


def get_ha_info(cached: bool = True) -> dict:
    """
    Get HA cluster information.
    
    Args:
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: HA cluster information
        
    Example:
        >>> from pytest_vxoa_systest.ai_api.gms import orchestrator_high_availability as ha
        >>> info = ha.get_ha_info()
        >>> print(f"HA enabled: {info.get('enabled')}")
    """
    logger.debug("get_ha_info")
    url = f"{GmsRestURL.ORCH_HA_INFO}?cached={str(cached).lower()}"
    return getGmsRestSession(url)


def get_ha_notification_config(cached: bool = True) -> dict:
    """
    Get HA notification configuration.
    
    Args:
        cached: Get data from cache. Defaults to True
    
    Returns:
        dict: HA notification configuration
        
    Example:
        >>> config = ha.get_ha_notification_config()
        >>> print(f"Email notifications: {config.get('emailEnabled')}")
    """
    logger.debug("get_ha_notification_config")
    url = f"{GmsRestURL.ORCH_HA_NOTIFICATION_CONFIG}?cached={str(cached).lower()}"
    return getGmsRestSession(url)


def update_ha_notification_config(config: Dict[str, Any]) -> dict:
    """
    Update HA notification configuration.
    
    Args:
        config: Notification configuration dictionary
    
    Returns:
        dict: Updated configuration response
        
    Example:
        >>> config = {"emailEnabled": True, "recipients": ["admin@example.com"]}
        >>> result = ha.update_ha_notification_config(config)
    """
    logger.debug(f"update_ha_notification_config: {config}")
    return putGmsRestSession(GmsRestURL.ORCH_HA_NOTIFICATION_CONFIG, config)


def get_ha_instances(cached: bool = True) -> dict:
    """
    Get HA instances list.
    
    Args:
        cached: Get data from cache. Defaults to True
    
    Returns:
        dict: List of HA instances
        
    Example:
        >>> instances = ha.get_ha_instances()
        >>> for instance in instances.get('instances', []):
        ...     print(f"Instance: {instance['hostname']}, Role: {instance['role']}")
    """
    logger.debug("get_ha_instances")
    url = f"{GmsRestURL.ORCH_HA_INSTANCES}?cached={str(cached).lower()}"
    return getGmsRestSession(url)


def update_ha_instances(instances: Dict[str, Any]) -> dict:
    """
    Update HA instances configuration.
    
    Args:
        instances: HA instances configuration dictionary
    
    Returns:
        dict: Updated instances response
        
    Example:
        >>> instances = {"instances": [{"hostname": "orch1", "role": "primary"}]}
        >>> result = ha.update_ha_instances(instances)
    """
    logger.debug(f"update_ha_instances: {instances}")
    return putGmsRestSession(GmsRestURL.ORCH_HA_INSTANCES, instances)


def delete_orch_instance(instance_id: str) -> dict:
    """
    Delete orchestrator instance from HA cluster.
    
    Args:
        instance_id: Instance ID to delete
    
    Returns:
        dict: Deletion response
        
    Example:
        >>> result = ha.delete_orch_instance("orch-secondary-1")
    """
    logger.debug(f"delete_orch_instance: {instance_id}")
    url = f"{GmsRestURL.ORCH_HA_INSTANCES}?instanceId={instance_id}"
    return deleteGmsRestSession(url)


def set_primary_instance(instance_id: str) -> dict:
    """
    Set primary orchestrator instance.
    
    Args:
        instance_id: Instance ID to set as primary
    
    Returns:
        dict: Update response
        
    Example:
        >>> result = ha.set_primary_instance("orch-node-2")
    """
    logger.debug(f"set_primary_instance: {instance_id}")
    data = {"instanceId": instance_id}
    return putGmsRestSession(GmsRestURL.ORCH_HA_PRIMARY, data)


def get_primary_status(cached: bool = True) -> dict:
    """
    Get primary instance HTTP status.
    
    Args:
        cached: Get data from cache. Defaults to True
    
    Returns:
        dict: Primary instance status
        
    Example:
        >>> status = ha.get_primary_status()
        >>> print(f"Primary status: {status.get('httpStatus')}")
    """
    logger.debug("get_primary_status")
    url = f"{GmsRestURL.ORCH_HA_PRIMARY_STATUS}?cached={str(cached).lower()}"
    return getGmsRestSession(url)


def configure_ha_reachability(config: Dict[str, Any]) -> dict:
    """
    Configure HA cluster reachability settings.
    
    Args:
        config: Reachability configuration dictionary
    
    Returns:
        dict: Configuration response
        
    Example:
        >>> config = {"checkInterval": 30, "timeout": 5}
        >>> result = ha.configure_ha_reachability(config)
    """
    logger.debug(f"configure_ha_reachability: {config}")
    return postGmsRestSession(GmsRestURL.ORCH_HA_REACHABILITY, config)


def get_ha_reachability(cached: bool = True) -> dict:
    """
    Get HA cluster reachability configuration.
    
    Args:
        cached: Get data from cache. Defaults to True
    
    Returns:
        dict: Reachability configuration
        
    Example:
        >>> config = ha.get_ha_reachability()
        >>> print(f"Check interval: {config.get('checkInterval')}s")
    """
    logger.debug("get_ha_reachability")
    url = f"{GmsRestURL.ORCH_HA_REACHABILITY}?cached={str(cached).lower()}"
    return getGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================


def is_ha_enabled() -> bool:
    """
    Check if HA is enabled.
    
    Returns:
        bool: True if HA is enabled, False otherwise
        
    Example:
        >>> if ha.is_ha_enabled():
        ...     print("High Availability is configured")
    """
    logger.debug("is_ha_enabled")
    try:
        info = get_ha_info()
        return bool(info and info.get('enabled'))
    except Exception as e:
        logger.warning(f"Failed to check HA status: {e}")
        return False


def get_primary_instance() -> Optional[Dict[str, Any]]:
    """
    Get primary orchestrator instance details.
    
    Returns:
        dict: Primary instance details, or None if not found
        
    Example:
        >>> primary = ha.get_primary_instance()
        >>> if primary:
        ...     print(f"Primary: {primary['hostname']}")
    """
    logger.debug("get_primary_instance")
    try:
        instances_data = get_ha_instances()
        instances = instances_data.get('instances', [])
        
        for instance in instances:
            if instance.get('role') == 'primary' or instance.get('isPrimary'):
                return instance
        
        return None
    except Exception as e:
        logger.warning(f"Failed to get primary instance: {e}")
        return None


def get_standby_instances() -> List[Dict[str, Any]]:
    """
    Get list of standby orchestrator instances.
    
    Returns:
        list: List of standby instance dictionaries
        
    Example:
        >>> standbys = ha.get_standby_instances()
        >>> print(f"Standby nodes: {len(standbys)}")
    """
    logger.debug("get_standby_instances")
    try:
        instances_data = get_ha_instances()
        instances = instances_data.get('instances', [])
        
        standbys = []
        for instance in instances:
            if instance.get('role') != 'primary' and not instance.get('isPrimary'):
                standbys.append(instance)
        
        return standbys
    except Exception as e:
        logger.warning(f"Failed to get standby instances: {e}")
        return []


def get_ha_cluster_status() -> Dict[str, Any]:
    """
    Get comprehensive HA cluster status.
    
    Returns:
        dict: Cluster status including all instances and their states
        
    Example:
        >>> status = ha.get_ha_cluster_status()
        >>> print(f"Total nodes: {status['totalNodes']}")
        >>> print(f"Primary: {status['primary']['hostname']}")
    """
    logger.debug("get_ha_cluster_status")
    
    try:
        info = get_ha_info()
        instances_data = get_ha_instances()
        instances = instances_data.get('instances', [])
        
        primary = None
        standbys = []
        
        for instance in instances:
            if instance.get('role') == 'primary' or instance.get('isPrimary'):
                primary = instance
            else:
                standbys.append(instance)
        
        return {
            'enabled': info.get('enabled', False),
            'totalNodes': len(instances),
            'primary': primary,
            'standbys': standbys,
            'standbyCount': len(standbys),
            'info': info
        }
    except Exception as e:
        logger.error(f"Failed to get cluster status: {e}")
        return {
            'enabled': False,
            'totalNodes': 0,
            'primary': None,
            'standbys': [],
            'standbyCount': 0,
            'error': str(e)
        }


def wait_for_primary_ready(timeout: int = 60, check_interval: int = 5) -> bool:
    """
    Wait for primary instance to be ready.
    
    Args:
        timeout: Maximum time to wait in seconds. Defaults to 60
        check_interval: Interval between checks in seconds. Defaults to 5
    
    Returns:
        bool: True if primary is ready, False if timeout
        
    Example:
        >>> if ha.wait_for_primary_ready(timeout=120):
        ...     print("Primary orchestrator is ready")
    """
    logger.debug(f"wait_for_primary_ready: timeout={timeout}s")
    
    import time
    elapsed = 0
    
    while elapsed < timeout:
        try:
            status = get_primary_status()
            if status.get('httpStatus') == 200 or status.get('ready'):
                logger.info("Primary instance is ready")
                return True
        except Exception as e:
            logger.debug(f"Primary not ready yet: {e}")
        
        time.sleep(check_interval)
        elapsed += check_interval
    
    logger.warning(f"Primary instance not ready after {timeout}s")
    return False
