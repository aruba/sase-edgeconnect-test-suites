"""
AI API GMS REST API Module

This module contains auto-generated REST API functions for HPE Aruba Networking 
EdgeConnect Orchestrator (formerly Ecorg GMS).

The functions are organized by API tags from the OpenAPI specification:
- Each tag has its own module file (e.g., login.py, appliance.py)
- Functions use the base REST session functions from api.common.gmsrestsession
- All functions validate response codes and return response data

Usage:
    from ai_api.gms.login import authenticationlogin1
    from ai_api.gms.appliance import approvedappliance42
    
    # Login
    response = authenticationlogin1(user="admin", password="<redacted>")
    
    # Get appliances
    appliances = approvedappliance42()

Available modules:
- login: Authentication and login operations
- appliance: Appliance management operations
- overlays: Overlay configuration and management
- alarm: Alarm monitoring and management
- apikey: API key management
- user: User account management
- group: Group management
- regions: Region management
- And 180+ more modules covering all Orchestrator REST APIs

See example_usage.py for usage examples.
"""

__version__ = '1.0.0'
__author__ = 'Auto-generated from OpenAPI specification'
