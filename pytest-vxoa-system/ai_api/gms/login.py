"""
Login REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: login

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_client_secret_key_used: Get the client secret key used for encryption and decryption.  This key is randomly generated when the orchestrator is started.
    - get_used_login_via_jwt_authentication: Used to login via JWT authentication
    - add_authentication_rest_api_http_session: Authentication for REST API HTTP Session
    - get_current_authentication_status_http: Get the current authentication status of the HTTP session
    - get_current_authentication_status_http_get: Get the current authentication status of the HTTP session
    - add_send_factor_code_user_mailbox: Send a 2-factor code to user's mailbox for 2-factor authentication
    - get_logout_current_http_session: Logout of current HTTP session
    - get_login_orchestrator_using_oauth_server: Login to Orchestrator using Oauth server
    - get_returns_oauth_state_token_needed: Returns the Oauth state token needed to login
    - add_authenticate_user_password_only_but: Authenticate user's password only, but doesn't mark user's status as login 
    - add_use_authenticate_via_saml: Use to authenticate via SAML
    - get_logout_orchestrator_via_saml: Logout of Orchestrator via SAML
    - add_check_two_factor_authentication_methods: Check the two factor authentication methods the user requires to login
    - add_check_two_factor_authentication_methods_post: Check the two factor authentication methods the user has active using a reset password token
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


def get_client_secret_key_used(
) -> dict:
    """
    Get the client secret key used for encryption and decryption.  This key is randomly generated when the orchestrator is started.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.AUTHENTICATION_ORCHESTRATORRANDOMIZER
    
    return getGmsRestSession(url)


def get_used_login_via_jwt_authentication(
) -> dict:
    """
    Used to login via JWT authentication
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.AUTHENTICATION_JWT
    
    return getGmsRestSession(url)


def add_authentication_rest_api_http_session(
    password: str,
    user: str,
    login_type: float = 0.0,
    token: str = "",
    randomizer: str = "",
    is_encrypted: bool = False,
) -> dict:
    """
    Authentication for REST API HTTP Session
    
    Args:
        password: Password
        user: User id
        login_type: login type, Local(0), RADIUS(1), TACACS+(2), OAuth(3), JWT(4), SAML(5). Defau...
        token: 2-factor code, it is optional if you are not using 2-factor for the user
        randomizer: Only required if isEncrypted is true
        is_encrypted: True if password is encrypted, false otherwise
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.AUTHENTICATION_LOGIN
    
    payload = {
        "password": password,
        "user": user,
        "loginType": login_type,
        "token": token,
        "randomizer": randomizer,
        "isEncrypted": is_encrypted,
    }
    
    return postGmsRestSession(url, payload)


def get_current_authentication_status_http(
) -> dict:
    """
    Get the current authentication status of the HTTP session
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.AUTHENTICATION_LOGINSTATUS
    
    return getGmsRestSession(url)


def get_current_authentication_status_http_get(
) -> dict:
    """
    Get the current authentication status of the HTTP session
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.AUTHENTICATION_ADVANCEPROPERTIES
    
    return getGmsRestSession(url)


def add_send_factor_code_user_mailbox(
    password: str,
    user: str,
    temp_code: bool = False,
    randomizer: str = "",
    is_encrypted: bool = False,
) -> dict:
    """
    Send a 2-factor code to user's mailbox for 2-factor authentication
    
    Args:
        password: Password
        user: User id
        temp_code: Request a temporary authentication code be sent to your email even if email b...
        randomizer: Only required if isEncrypted is true
        is_encrypted: True if password is encrypted, false otherwise
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.AUTHENTICATION_LOGINTOKEN
    
    payload = {
        "password": password,
        "user": user,
        "TempCode": temp_code,
        "randomizer": randomizer,
        "isEncrypted": is_encrypted,
    }
    
    return postGmsRestSession(url, payload)


def get_logout_current_http_session(
) -> dict:
    """
    Logout of current HTTP session
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.AUTHENTICATION_LOGOUT
    
    return getGmsRestSession(url)


def get_login_orchestrator_using_oauth_server(
) -> dict:
    """
    Login to Orchestrator using Oauth server
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.AUTHENTICATION_OAUTH_REDIRECT
    
    return getGmsRestSession(url)


def get_returns_oauth_state_token_needed(
) -> dict:
    """
    Returns the Oauth state token needed to login
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.AUTHENTICATION_OAUTH_STATETOKEN
    
    return getGmsRestSession(url)


def add_authenticate_user_password_only_but(
    password: str,
    user: str,
    randomizer: str = "",
    is_encrypted: bool = False,
) -> dict:
    """
    Authenticate user's password only, but doesn't mark user's status as login 
    
    Args:
        password: Password
        user: User id
        randomizer: Only required if isEncrypted is true
        is_encrypted: True if password is encrypted, false otherwise
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.AUTHENTICATION_PASSWORD_VALIDATION
    
    payload = {
        "password": password,
        "user": user,
        "randomizer": randomizer,
        "isEncrypted": is_encrypted,
    }
    
    return postGmsRestSession(url, payload)


def add_use_authenticate_via_saml(
) -> dict:
    """
    Use to authenticate via SAML
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.AUTHENTICATION_SAML2_CONSUME
    
    return postGmsRestSession(url, {})


def get_logout_orchestrator_via_saml(
) -> dict:
    """
    Logout of Orchestrator via SAML
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.AUTHENTICATION_SAML2_LOGOUT
    
    return getGmsRestSession(url)


def add_check_two_factor_authentication_methods(
    password: str,
    user: str,
    randomizer: str = "",
    is_encrypted: bool = False,
) -> dict:
    """
    Check the two factor authentication methods the user requires to login
    
    Args:
        password: Password
        user: User id
        randomizer: Only required if isEncrypted is true
        is_encrypted: True if password is encrypted, false otherwise
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.AUTHENTICATION_USERAUTHTYPE
    
    payload = {
        "password": password,
        "user": user,
        "randomizer": randomizer,
        "isEncrypted": is_encrypted,
    }
    
    return postGmsRestSession(url, payload)


def add_check_two_factor_authentication_methods_post(
    token: str,
) -> dict:
    """
    Check the two factor authentication methods the user has active using a reset password token
    
    Args:
        token: Token for the reset password request
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.AUTHENTICATION_USERAUTHTYPETOKEN
    
    payload = {
        "token": token,
    }
    
    return postGmsRestSession(url, payload)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_login(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure login with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_login(config, gms)
    """
    logger.info(f"Configuring login: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_login is a template - customize for your use case")
    return {}


def create_multiple_logins(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple logins.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_logins(configs, gms)
    """
    logger.info(f"Creating {len(configs)} login(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_login(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create login: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} login(s)")
    return results

