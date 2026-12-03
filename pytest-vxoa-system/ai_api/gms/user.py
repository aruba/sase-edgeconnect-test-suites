"""
User REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: user

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    Base API Functions:
    - get_returns_user_gets_user_username: Returns user details. Gets user by username if provided
    - create_new_user_updates_status: Creates a new user or updates it. Status: Active/Inactive. Role: Admin Manager/Network Monitor
    - delete_specified_user: Deletes the specified user
    - add_forgot_password: Forgot password
    - get_returns_barcode_scan_with_authentication: Returns a barcode to scan with an authentication application to set up app based two factor authentication for your account
    - add_resets_user_password: Resets user password
    - change_user_password: Changes user password
    - get_checks_password_common_word: Checks if password is a common word
    - get_returns_notifypasswordexpiry_user: Returns notifyPasswordExpiry user details
    
    Helper Functions:
    - configure_user: Configure user wrapper
    - create_multiple_users: Create multiple users in batch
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


def get_returns_user_gets_user_username(username: Optional[str] = None) -> dict:
    """
    Returns user details. Gets user by username if provided.
    
    Args:
        username: Optional username to get specific user. If None, gets all users.
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving user details{f' for {username}' if username else ' (all users)'}")
    url = GmsRestURL.USERS
    if username:
        url = f"{url}?username={username}"
    
    return getGmsRestSession(url)


def create_new_user_updates_status(
    create_display_time: str,
    email: str,
    first_name: str,
    is_two_factor_email: bool,
    is_two_factor_time: bool,
    last_name: str,
    password: str,
    phone: str,
    repeat_password: str,
    role: str,
    status: str,
    user_pk: str,
    username: str,
) -> dict:
    """
    Creates a new user or updates it. 'Status: Active/Inactive. Role: Admin Manager/Network Monitor'
    
    Args:
        create_display_time: No description
        email: No description
        first_name: No description
        is_two_factor_email: No description
        is_two_factor_time: No description
        last_name: No description
        password: No description
        phone: No description
        repeat_password: No description
        role: 'Admin Manager' for admin role, 'Network Monitor' for monitor role
        status: Takes values 'Active' or 'Inactive'
        user_pk: Primary key of the user object. Leave it empty if you are creating new user
        username: No description
    
    Returns:
        dict: API response
    """
    logger.info(f"Creating/updating user '{username}' with role '{role}' and status '{status}'")
    url = GmsRestURL.USERS
    
    payload = {
        "createDisplayTime": create_display_time,
        "email": email,
        "firstName": first_name,
        "isTwoFactorEmail": is_two_factor_email,
        "isTwoFactorTime": is_two_factor_time,
        "lastName": last_name,
        "password": password,
        "phone": phone,
        "repeatPassword": repeat_password,
        "role": role,
        "status": status,
        "userPk": user_pk,
        "username": username,
    }
    
    return postGmsRestSession(url, payload)


def delete_specified_user(username: str) -> dict:
    """
    Deletes the specified user.
    
    Args:
        username: Username of the user to delete
    
    Returns:
        dict: API response
    """
    logger.info(f"Deleting specified user '{username}'")
    url = f"{GmsRestURL.USERS}?username={username}"
    
    return deleteGmsRestSession(url)


def add_forgot_password(
    user_name: str,
) -> dict:
    """
    Forgot password
    
    Args:
        user_name: User name
    
    Returns:
        dict: API response
    """
    logger.info(f"Processing forgot password for user '{user_name}'")
    url = GmsRestURL.USERS_FORGOTPASSWORD
    
    payload = {
        "userName": user_name,
    }
    
    return postGmsRestSession(url, payload)


def get_returns_barcode_scan_with_authentication() -> dict:
    """
    Returns a barcode to scan with an authentication application to set up app based two factor authentication for your account
    
    
    Returns:
        dict: API response
    """
    logger.debug("Retrieving 2FA barcode for authentication app")
    url = GmsRestURL.USERS_NEWTFAKEY
    
    return getGmsRestSession(url)


def add_resets_user_password(
    confirm_password: str,
    id: str,
    password: str,
    new_tfa_code: bool,
    tfa_app: bool,
    tfa_email: bool,
) -> dict:
    """
    Resets user password
    
    Args:
        confirm_password: confirmPassword
        id: Reset Password Identifier
        password: password
        new_tfa_code: Two Factor Authentication
        tfa_app: Use application based two factor authentication
        tfa_email: Use email based two factor authentication
    
    Returns:
        dict: API response
    """
    logger.info(f"Resetting password for user '{id}'")
    url = GmsRestURL.USERS_RESETPASSWORD
    
    payload = {
        "confirmPassword": confirm_password,
        "id": id,
        "password": password,
        "newTfaCode": new_tfa_code,
        "tfaApp": tfa_app,
        "tfaEmail": tfa_email,
    }
    
    return postGmsRestSession(url, payload)


def change_user_password(
    new_password: str,
    old_password: str,
) -> dict:
    """
    Changes user password
    
    Args:
        new_password: No description
        old_password: No description
    
    Returns:
        dict: API response
    """
    logger.info("Changing user password")
    url = GmsRestURL.USERS_PASSWORD
    
    payload = {
        "newPassword": new_password,
        "oldPassword": old_password,
    }
    
    return postGmsRestSession(url, payload)


def get_checks_password_common_word() -> dict:
    """
    Checks if password is a common word
    
    
    Returns:
        dict: API response
    """
    logger.debug("Checking if password is a common word")
    url = GmsRestURL.USERS_VALIDATECOMMONWORDS
    
    return getGmsRestSession(url)


def get_returns_notifypasswordexpiry_user() -> dict:
    """
    Returns notifyPasswordExpiry user details.
    
    
    Returns:
        dict: API response
    """
    logger.debug("Retrieving notifyPasswordExpiry user details")
    url = GmsRestURL.USERS_NOTIFYPASSWORDEXPIRY
    
    return getGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_user(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure user with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_user(config, gms)
    """
    logger.info(f"Configuring user: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_user is a template - customize for your use case")
    return {}


def create_multiple_users(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple users.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_users(configs, gms)
    """
    logger.info(f"Creating {len(configs)} user(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_user(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create user: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} user(s)")
    return results

