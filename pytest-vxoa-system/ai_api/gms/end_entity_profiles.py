"""
End Entity Profiles REST API wrapper functions.

Manually created from Orchestrator (GMS) OpenAPI specification.
Tag: End Entity Profiles

End entity profiles define certificate enrollment policies and constraints
for PKI certificate management.

Functions:
    Base API Functions:
    - get_end_entity_profiles: Get all end entity profiles
    - create_end_entity_profile: Create end entity profile
    - update_end_entity_profile: Update end entity profile
    - delete_end_entity_profile: Delete end entity profile
    
    Helper Functions:
    - get_profile_by_name: Get profile by name
    - profile_exists: Check if profile exists
    - delete_all_profiles: Delete all end entity profiles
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


def get_end_entity_profiles(cached: bool = True) -> dict:
    """
    Get all end entity profiles.
    
    Args:
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: End entity profiles list
        
    Example:
        >>> from pytest_vxoa_systest.ai_api.gms import end_entity_profiles
        >>> profiles = end_entity_profiles.get_end_entity_profiles()
        >>> for profile in profiles.get('profiles', []):
        ...     print(f"Profile: {profile['name']}")
    """
    logger.debug("get_end_entity_profiles")
    url = f"{GmsRestURL.SECURITY_END_ENTITY_PROFILES}?cached={str(cached).lower()}"
    return getGmsRestSession(url)


def create_end_entity_profile(profile: Dict[str, Any]) -> dict:
    """
    Create end entity profile.
    
    Args:
        profile: End entity profile configuration dictionary
    
    Returns:
        dict: Created profile response
        
    Example:
        >>> profile = {
        ...     "name": "DeviceProfile",
        ...     "certificateAuthority": "CA1",
        ...     "validityDays": 365
        ... }
        >>> result = end_entity_profiles.create_end_entity_profile(profile)
    """
    logger.debug(f"create_end_entity_profile: {profile.get('name')}")
    return postGmsRestSession(GmsRestURL.SECURITY_END_ENTITY_PROFILES, profile)


def update_end_entity_profile(profile: Dict[str, Any]) -> dict:
    """
    Update end entity profile.
    
    Args:
        profile: End entity profile configuration dictionary with updates
    
    Returns:
        dict: Updated profile response
        
    Example:
        >>> profile = {"name": "DeviceProfile", "validityDays": 730}
        >>> result = end_entity_profiles.update_end_entity_profile(profile)
    """
    logger.debug(f"update_end_entity_profile: {profile.get('name')}")
    return putGmsRestSession(GmsRestURL.SECURITY_END_ENTITY_PROFILES, profile)


def delete_end_entity_profile(profile_name: str) -> dict:
    """
    Delete end entity profile.
    
    Args:
        profile_name: Name of the profile to delete
    
    Returns:
        dict: Deletion response
        
    Example:
        >>> result = end_entity_profiles.delete_end_entity_profile("DeviceProfile")
    """
    logger.debug(f"delete_end_entity_profile: {profile_name}")
    url = f"{GmsRestURL.SECURITY_END_ENTITY_PROFILES}?name={profile_name}"
    return deleteGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================


def get_profile_by_name(name: str, cached: bool = True) -> Optional[Dict[str, Any]]:
    """
    Get end entity profile by name.
    
    Args:
        name: Profile name to find
        cached: Get data from cache. Defaults to True
    
    Returns:
        dict: Profile data if found, None otherwise
        
    Example:
        >>> profile = end_entity_profiles.get_profile_by_name("DeviceProfile")
        >>> if profile:
        ...     print(f"CA: {profile.get('certificateAuthority')}")
    """
    logger.debug(f"get_profile_by_name: {name}")
    
    try:
        all_profiles = get_end_entity_profiles(cached=cached)
        profiles = all_profiles.get('profiles', [])
        
        for profile in profiles:
            if profile.get('name') == name:
                return profile
        
        return None
    except Exception as e:
        logger.warning(f"Failed to get profile by name: {e}")
        return None


def profile_exists(name: str) -> bool:
    """
    Check if end entity profile exists.
    
    Args:
        name: Profile name to check
    
    Returns:
        bool: True if profile exists, False otherwise
        
    Example:
        >>> if end_entity_profiles.profile_exists("DeviceProfile"):
        ...     print("Profile exists")
    """
    logger.debug(f"profile_exists: {name}")
    return get_profile_by_name(name) is not None


def delete_all_profiles() -> List[dict]:
    """
    Delete all end entity profiles.
    
    Returns:
        list: List of deletion responses
        
    Example:
        >>> results = end_entity_profiles.delete_all_profiles()
        >>> print(f"Deleted {len(results)} profiles")
    """
    logger.debug("delete_all_profiles")
    results = []
    
    try:
        all_profiles = get_end_entity_profiles(cached=False)
        profiles = all_profiles.get('profiles', [])
        
        for profile in profiles:
            profile_name = profile.get('name')
            if profile_name:
                try:
                    result = delete_end_entity_profile(profile_name)
                    results.append({'name': profile_name, 'status': 'success', 'response': result})
                except Exception as e:
                    logger.warning(f"Failed to delete profile {profile_name}: {e}")
                    results.append({'name': profile_name, 'status': 'failed', 'error': str(e)})
        
        return results
    except Exception as e:
        logger.error(f"Failed to delete all profiles: {e}")
        return results


def create_multiple_profiles(profiles: List[Dict[str, Any]]) -> List[dict]:
    """
    Create multiple end entity profiles.
    
    Args:
        profiles: List of profile configuration dictionaries
    
    Returns:
        list: List of creation responses
        
    Example:
        >>> profiles = [
        ...     {"name": "Profile1", "validityDays": 365},
        ...     {"name": "Profile2", "validityDays": 730}
        ... ]
        >>> results = end_entity_profiles.create_multiple_profiles(profiles)
    """
    logger.debug(f"create_multiple_profiles: {len(profiles)} profiles")
    results = []
    
    for profile in profiles:
        try:
            result = create_end_entity_profile(profile)
            results.append({'name': profile.get('name'), 'status': 'success', 'response': result})
        except Exception as e:
            logger.warning(f"Failed to create profile {profile.get('name')}: {e}")
            results.append({'name': profile.get('name'), 'status': 'failed', 'error': str(e)})
    
    return results
