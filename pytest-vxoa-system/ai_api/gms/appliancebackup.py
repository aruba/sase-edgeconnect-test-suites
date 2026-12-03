"""
REST API functions for appliancebackup

This module provides functions to interact with the Appliancebackup REST API endpoints.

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


def add_backup_appliance(comment, nePks=None):
    """
    Backup appliance configuration to Orchestrator database

    Endpoint: POST /appliance/backup

    Parameters:
        comment (string, required)
        nePks (array, optional): List of appliance primary keys

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLIANCE_BACKUP_NEID
    data = {}
    if comment is not None:
        data["comment"] = comment
    if nePks is not None:
        data["nePks"] = nePks

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def delete_one_specified(backupFilePk):
    """
    Delete one specified backup record from the database table.

    Endpoint: DELETE /appliance/backup

    Parameters:
        backupFilePk (number, required): Primary key of the backup record.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLIANCE_BACKUP_NEID
    query_params = []
    if backupFilePk is not None:
        query_params.append(f"backupFilePk={backupFilePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def get_backup_history(nePk, runningConfig=None, id=None):
    """
    Get backup history.

    Endpoint: GET /appliance/backup

    Parameters:
        nePk (string, required): Primary key of the appliance
        runningConfig (boolean, optional): Whether to return runningConfig, true by default
        id (integer, optional): Primary key of the file

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLIANCE_BACKUP_NEID
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if runningConfig is not None:
        query_params.append(f"runningConfig={runningConfig}")
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_restore_appliance(nePk, backupFilePk):
    """
    Restore the appliance from the specified back.

    Endpoint: POST /appliance/restore

    Parameters:
        nePk (string, required): Appliance primary key
        backupFilePk (integer, required): The backup file's id.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLIANCE_RESTORE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if backupFilePk is not None:
        data["backupFilePk"] = backupFilePk

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_fetch_appliance_restore_status(nePk):
    """
    Fetch status of appliance restore

    Endpoint: GET /appliance/restore/status

    Parameters:
        nePk (string, required): Appliance primary key

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLIANCE_RESTORE_STATUS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_bulk_restore(restore_requests):
    """
    Bulk restore of appliances

    The request body is an array of nePk and the backup file id to which the appliance needs to be restored.

    Endpoint: POST /appliance/restore/bulk

    Parameters:
        restore_requests (list, required): Array of BulkRestoreRequest objects
            Each object contains:
            - nePk (string, required): NePk Id
            - backupFileId (number, required): Backup file Id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
        
    Example:
        >>> requests = [
        ...     {"nePk": "1.NE", "backupFileId": 123},
        ...     {"nePk": "2.NE", "backupFileId": 456}
        ... ]
        >>> add_bulk_restore(requests)
    """
    url = GmsRestURL.APPLIANCE_RESTORE_BULK
    response = postGmsRestSession(url, restore_requests)
    
    # Validate response
    # Expected success codes: 200
    return response

