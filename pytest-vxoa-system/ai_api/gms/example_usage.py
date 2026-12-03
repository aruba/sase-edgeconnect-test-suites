"""
Example usage of generated REST API functions

This file demonstrates how to use the auto-generated REST API functions
from the ai_common_gms module with the new meaningful function names.
"""

# Example 1: Login to Orchestrator
from api.ai_common_gms.login_rest import (
    post_authentication_rest_api_http_session,
    get_current_authentication_status_http_session,
    get_logout_current_http_session
)
import lab_credentials

def example_login():
    """Example: Login to Orchestrator"""
    try:
        # Login with username and password
        response = post_authentication_rest_api_http_session(
            user="admin",
            password=lab_credentials.get('web_password'),
            loginType=0  # Local authentication
        )
        print("Login successful:", response)
        
        # Check login status
        status = get_current_authentication_status_http_session()
        print("Login status:", status)
        
        # Logout
        get_logout_current_http_session()
        print("Logged out successfully")
        
    except Exception as e:
        print(f"Login error: {e}")


# Example 2: Get appliances
from api.ai_common_gms.appliance_rest import get_all_approved_appliances

def example_get_appliances():
    """Example: Get all approved appliances"""
    try:
        appliances = get_all_approved_appliances()
        print(f"Found {len(appliances)} appliances")
        for appliance in appliances:
            print(f"  - {appliance.get('hostName')} ({appliance.get('nePk')})")
    except Exception as e:
        print(f"Error getting appliances: {e}")


# Example 3: Manage zones
from api.ai_common_gms.zones_rest import (
    get_all_zones_defined_orchestrator,
    add_edit_zones
)

def example_get_zones():
    """Example: Get zones configuration"""
    try:
        zones = get_all_zones_defined_orchestrator(allVRFZones=False)
        print("Zones:", zones)
    except Exception as e:
        print(f"Error getting zones: {e}")


# Example 4: Manage API keys
from api.ai_common_gms.apikey_rest import (
    get_list_all_api_keys,
    add_new_api_key,
    delete_api_key_entry,
    update_api_key_entry
)

def example_api_keys():
    """Example: Manage API keys"""
    try:
        # Get all API keys
        keys = get_list_all_api_keys()
        print("API Keys:", keys)
        
        # Get specific API key by name
        key = get_list_all_api_keys(name="my-api-key")
        print("Specific key:", key)
        
        # Update API key
        update_api_key_entry(
            name="my-api-key",
            active=True,
            expiration=1735689600,  # Unix timestamp
            permission="net_read",
            description="Read-only API key"
        )
        print("API key updated")
        
    except Exception as e:
        print(f"Error managing API keys: {e}")


# Example 5: Get overlays
from api.ai_common_gms.overlays_rest import get_max_number_overlays

def example_get_overlays():
    """Example: Get overlay information"""
    try:
        max_overlays = get_max_number_overlays()
        print(f"Maximum overlays allowed: {max_overlays}")
    except Exception as e:
        print(f"Error getting overlays: {e}")


if __name__ == "__main__":
    print("=" * 60)
    print("REST API Usage Examples")
    print("=" * 60)
    
    # Uncomment the examples you want to run:
    # example_login()
    # example_get_appliances()
    # example_get_zones()
    # example_api_keys()
    # example_get_overlays()
    
    print("\nNote: Make sure to configure your GMS connection in")
    print("      api.common.globals.GmsTestGlobals before running these examples.")

