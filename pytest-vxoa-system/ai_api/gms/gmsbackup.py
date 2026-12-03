"""
REST API functions for gmsbackup

This module provides functions to interact with the Gmsbackup REST API endpoints.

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


def get_orchestrator_backup():
    """
    Returns orchestrator backup information

    There is only one orchestrator backup schedule job. Include the orchestrator configuration and orchestrator schedule information. Both the configuration and schedule information can be empty.

    Endpoint: GET /gms/backup

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_BACKUP
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_update_orchestrator(backup_config):
    """
    add or update orchestrator backup config data

    Endpoint: POST /gms/backup/config

    Parameters:
        backup_config (dict, required): GmsBackupConfigObject with the following properties:
            {
                "directory": string (required) - The directory of the remote server,
                "hostname": string (required) - The hostname of the remote server,
                "maxBackups": integer (required) - The number of backup files in the directory (default: 10),
                "password": string (required) - The password of the remote server,
                "port": integer (required) - The port of the remote server (default: 21),
                "protocol": integer (required) - The protocol of the remote server (default: 2),
                "username": string (required) - The username of the remote server
            }

    Expected Response Codes:
        200: No response was specified

    Example:
        config = {
            "hostname": "backup.example.com",
            "port": 21,
            "username": "backupuser",
            "password": "<redacted>",
            "directory": "/backups/gms",
            "protocol": 2,
            "maxBackups": 10
        }
        add_update_orchestrator(config)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_BACKUP_CONFIG
    response = postGmsRestSession(url, backup_config)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_blueprint_template(mode, download):
    """
    Create blueprint template

    Endpoint: GET /gms/backup/exportTemplate

    Parameters:
        mode (string, required): 'template' or 'migration'
        download (string, required): any value would be considered true

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_BACKUP_EXPORTTEMPLATE
    query_params = []
    if mode is not None:
        query_params.append(f"mode={mode}")
    if download is not None:
        query_params.append(f"download={download}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_test_orchestrator(backup_config):
    """
    Test the orchestrator backup remote server whether can connect.

    Endpoint: POST /gms/backup/testConnection

    Parameters:
        backup_config (dict, required): GmsBackupConfigObject (same structure as add_update_orchestrator)

    Expected Response Codes:
        200: No response was specified

    Example:
        config = {
            "hostname": "backup.example.com",
            "port": 21,
            "username": "testuser",
            "password": "<redacted>",
            "directory": "/test",
            "protocol": 2,
            "maxBackups": 5
        }
        add_test_orchestrator(config)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_BACKUP_TESTCONNECTION
    response = postGmsRestSession(url, backup_config)
    
    # Validate response
    # Expected success codes: 200
    return response

