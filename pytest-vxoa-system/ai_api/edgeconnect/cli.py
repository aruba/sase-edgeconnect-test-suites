"""
Cli REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: cli

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - add_run_single_cli_command_appliance: Run single cli command on the appliance
    - add_run_multiple_cli_commands_appliance: Run multiple cli commands on the appliance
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


def add_run_single_cli_command_appliance(
    appliance: dict,
    command: str,
) -> dict:
    """
    Run single cli command on the appliance
    
    Args:
        appliance: Appliance dict object with session
        command: cli command
    
    Returns:
        dict: API response
    
    Example:
        >>> add_run_single_cli_command_appliance(appliance, command="example")
    """
    logger.debug(f"add_run_single_cli_command_appliance(appliance={appliance})")
    
    url = RestURL.CLI
    
    payload = {
        "command": command,
    }
    
    return appliancePostBySp(url, payload, appliance)


def add_run_multiple_cli_commands_appliance(
    appliance: dict,
    commands: List[str],
) -> dict:
    """
    Run multiple cli commands on the appliance
    
    Args:
        appliance: Appliance dict object with session
        commands: An array of cli commands. They are executed in the same order
    
    Returns:
        dict: API response
    
    Example:
        >>> add_run_multiple_cli_commands_appliance(appliance, commands={...})
    """
    logger.debug(f"add_run_multiple_cli_commands_appliance(appliance={appliance})")
    
    url = RestURL.CLI_MULTIPLE
    
    payload = {
        "commands": commands,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_cli(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure cli with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_cli("<redacted-ip>", config)
    """
    logger.info(f"Configuring cli on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_cli is a template - customize for your use case")
    return {}

