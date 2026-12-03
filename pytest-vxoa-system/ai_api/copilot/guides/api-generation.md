# API Generation Guide

## 🔴 MANDATORY PRE-GENERATION WORKFLOW

**When user says `[API]` - Execute these steps IN ORDER:**

### Step 1: Ask API Type (BLOCKING)
```
Question: "Generate EdgeConnect or GMS/Orchestrator APIs?"
Options: EdgeConnect | GMS/Orchestrator
DO NOT proceed without answer
```

### Step 2: Ask Spec Source (BLOCKING)
```
Question: "Use existing OpenAPI spec or download from testbed?"
Options:
  1. Use existing spec (quick)
  2. Download from testbed (recommended)
DO NOT proceed without answer
```

### Step 3: Ask Testbed Name (BLOCKING - if download selected)
```
Question: "Which testbed?"
Accept: FREE TEXT INPUT
Then run: python3 ai_api/utils/download_swagger_[edgeconnect|gms].py --testbed {NAME}
```

### Step 4: Execute Generator
```
✅ NOW run generator command:
python3 ai_api/utils/generate_edgeconnect_api_modules.py --tags {TAGS} --force
# OR
python3 ai_api/utils/generate_gms_api_modules.py --tags {TAGS} --force
```

**Generator Handles**:
- SHA256 cache checking (skips if no changes)
- Framework integration
- Syntax validation
- PEP 8 compliance

---

## Generator Scripts

**Location**: `pytest-vxoa-system_path/ai_api/utils/`

**EdgeConnect**:
```bash
python3 ai_api/utils/generate_edgeconnect_api_modules.py

# Options
--tags bgp,vrf,ospf    # Specific tags
--force                # Regenerate even if cached
--incremental          # Skip template scan (~6x faster)
--validate-only        # Check without generating
```

**GMS/Orchestrator**:
```bash
python3 ai_api/utils/generate_gms_api_modules.py
# Same options as EdgeConnect
```

**Download Specs**:
```bash
python3 ai_api/utils/download_swagger_edgeconnect.py --testbed {name}
python3 ai_api/utils/download_swagger_gms.py --testbed {name}
```

---

## Tag-Based Organization

**Rule**: Each OpenAPI tag → One Python module

```
OpenAPI tag: "bgp"           → ai_api/edgeconnect/bgp.py
OpenAPI tag: "routeMaps"     → ai_api/edgeconnect/route_maps.py
OpenAPI tag: "vrfZonesMap"   → ai_api/edgeconnect/vrf_zones_map.py
OpenAPI tag: "zones"         → ai_api/gms/zones.py
```

**Tag Conversion**: camelCase → snake_case
- `"routeMaps"` → `route_maps.py`
- `"flowRedirection"` → `flow_redirection.py`
- `"deploymentConfiguration"` → `deployment.py` (simplified)

---

## Framework Integration Pattern

**MANDATORY for all generated code**:

```python
from api.common.appliancerestsession import (
    RestURL,
    applianceGetBySp,
    appliancePostBySp,
    applianceRestDeleteBySp
)

def get_bgp_system_config(appliance: dict, vrf: str = "Default") -> dict:
    """Get BGP system configuration."""
    url = RestURL.BGP_CONFIG
    return applianceGetBySp(url, appliance)

def set_bgp_system_config(
    appliance: dict,
    local_as: int,
    router_id: str,
    enable: bool = True
) -> dict:
    """Configure BGP system settings."""
    config = {
        "local_as": local_as,
        "router_id": router_id,
        "enable": enable
    }
    url = RestURL.BGP_CONFIG
    return appliancePostBySp(url, config, appliance)
```

**Helper Functions Available**:
- `applianceGetBySp(url, appliance)` - GET
- `appliancePostBySp(url, data, appliance)` - POST
- `appliancePutBySp(url, data, appliance)` - PUT
- `applianceRestDeleteBySp(url, appliance)` - DELETE
- `applianceRestPatchBySp(url, data, appliance)` - PATCH

**What Helpers Provide**:
- Authentication (automatic login)
- Session management
- Logging (debug/info/error)
- Error handling (enhanced exceptions)
- Retry logic
- SSL handling
- JSON encoding/decoding

---

## URL Constant Management

**MANDATORY**: Never hardcode URLs - use RestURL constants

### Check if Constant Exists
```bash
grep "BGP_CONFIG" api/common/appliancerestsession.py
```

### Add New Constant
```python
# In api/common/appliancerestsession.py
class RestURL(object):
    BGP_CONFIG = "bgp/config/system"
    BGP_CONFIG_NEIGHBOR = "bgp/config/neighbor"
    
    # NEW endpoints
    BGP_CONFIG_NEIGHBOR_IP = "bgp/config/neighbor/%s"  # Path parameter
    VRF_BGP_CONFIG = "bgp/config/vrfs/%s/system"
```

### Use in Function
```python
def delete_bgp_neighbor(appliance: dict, neighbor_ip: str) -> dict:
    """Delete BGP neighbor."""
    url = RestURL.BGP_CONFIG_NEIGHBOR_IP % neighbor_ip
    return applianceRestDeleteBySp(url, appliance)
```

---

## Function Naming Strategy

**Priority Order**:

1. **OpenAPI `summary`** (HIGHEST)
   ```json
   {"summary": "Retrieves all USB-LTE configuration data"}
   → get_all_usb_lte_configuration()
   ```

2. **OpenAPI `description`**
   ```json
   {"description": "Delete specific BGP neighbor by IP"}
   → delete_bgp_neighbor()
   ```

3. **Endpoint path + HTTP method**
   ```
   DELETE /bgp/config/neighbor/{ip}
   → delete_bgp_neighbor()
   ```

4. **operationId** (LAST RESORT - convert to snake_case)
   ```json
   {"operationId": "bgpNeighborPOST"}
   → add_bgp_neighbor()  # Infer "add" from POST
   ```

**HTTP Method Mapping**:
| HTTP | Verb |
|------|------|
| GET | `get_`, `retrieve_`, `list_` |
| POST | `add_`, `create_`, `configure_` |
| PUT | `update_`, `replace_` |
| PATCH | `update_`, `modify_` |
| DELETE | `delete_`, `remove_` |

---

## Approach 1: Individual Parameters (DEFAULT)

**Use when**: 1-50 parameters, flat structure

```python
def add_bgp_neighbor(
    appliance: dict,
    neighbor_ip: str,
    remote_as: int,
    local_interface: str,
    hold_time: int = 180,
    keepalive: int = 60,
    password: str = "",
    enable: bool = True
) -> dict:
    """Add BGP neighbor."""
    config = {
        "self": neighbor_ip,
        "remote_as": remote_as,
        "lcl_interface": local_interface,
        "hold": hold_time,
        "ka": keepalive,
        "password": password,
        "enable": enable
    }
    url = RestURL.BGP_CONFIG_NEIGHBOR
    return appliancePostBySp(url, {neighbor_ip: config}, appliance)
```

**Benefits**:
- ✅ IDE autocomplete
- ✅ Type safety
- ✅ Self-documenting
- ✅ Sensible defaults

---

## Dict Parameter Approach (Complex Endpoints)

**Use when**:
- 100+ parameters
- Dynamic keys
- Deep nesting (3+ levels)
- Get-modify-update pattern

```python
def update_deployment(appliance: dict, deployment_data: dict) -> dict:
    """
    Update deployment profile.
    
    Use get-modify-update pattern:
    1. dep = get_deployment(appliance)
    2. dep['sysConfig']['mode'] = 'router'
    3. update_deployment(appliance, dep)
    """
    url = RestURL.DEPLOYMENT
    return appliancePostBySp(url, deployment_data, appliance)
```

---

## Consolidated Utility Functions

**Pattern**: Generator creates TWO types:

1. **OpenAPI Building Blocks** (Direct 1:1 wrappers)
2. **Consolidated Utilities** (High-level helpers)

**Example Module Structure**:
```python
# Part 1: Building Blocks (Lines 1-791)
def get_bgp_system_config(...): pass
def post_bgp_system_config(...): pass

# Part 2: Consolidated Utilities (Lines 792-1934)
def configure_bgp_system(
    appliance: dict,
    local_as: int,
    router_id: str,
    enable: bool = True,
    vrf: Optional[str] = None,
    **kwargs
) -> dict:
    """
    Complete BGP setup with all parameters.
    
    Consolidates template patterns:
        - SystemVxoaBGPvrf.configbgp()
        - System_Vxoa_BGP_Temp.bgp_config()
    
    Example:
        >>> configure_bgp_system(appliance, local_as=100, router_id="<redacted-ip>")
    """
    vrf_param = "Default" if vrf is None else vrf
    config = {
        "local_as": local_as,
        "router_id": router_id,
        "enable": enable,
        **kwargs
    }
    return post_bgp_system_config(appliance, config, vrf=vrf_param)
```

---

## Incremental Update Workflow

**Use Case**: Minor spec updates without full template scan

```bash
# Initial generation (scans templates ~30s)
python3 ai_api/utils/generate_edgeconnect_api_modules.py --tags bgp

# Incremental update (skips templates ~5s)
python3 ai_api/utils/generate_edgeconnect_api_modules.py --tags bgp --incremental
```

**Output Indicators**:
```
Initial Mode:
✅ bgp: 26 functions generated
  ✅ Generated 10 consolidated utility functions

Incremental Mode:
📦 Incremental Mode Enabled
ℹ️  Skipping template consolidation
✅ bgp: 26 functions generated
  ✅ Preserved existing consolidated functions
```

---

## Self-Validation Checklist

**Before presenting code, verify**:
- ✅ Python syntax valid (AST parse)
- ✅ Function names valid identifiers
- ✅ Dict keys have quotes
- ✅ 4-space indentation
- ✅ Docstrings properly indented
- ✅ No TODO comments
- ✅ Type hints on ALL parameters
- ✅ Return type annotation

**If ANY fail → Auto-regenerate, don't show user**

---

## Common Patterns

**VRF-Aware Functions**:
```python
def configure_ospf_system(
    appliance: dict,
    area_id: str,
    router_id: str,
    vrf: Optional[str] = None
) -> dict:
    """Configure OSPF (VRF-aware)."""
    vrf_param = "Default" if vrf is None else vrf
    # Use VRF in URL or payload
```

**Path Parameters**:
```python
def delete_zone_by_id(appliance: dict, zone_id: int) -> dict:
    """Delete zone by ID."""
    url = RestURL.ZONE_ID % zone_id
    return applianceRestDeleteBySp(url, appliance)
```

**Query Parameters**:
```python
def get_alarms(
    appliance: dict,
    severity: Optional[str] = None,
    limit: int = 100
) -> dict:
    """Get alarms with filtering."""
    params = {"severity": severity, "limit": limit}
    params = {k: v for k, v in params.items() if v is not None}
    url = RestURL.ALARM
    return applianceGetBySp(url, appliance, params=params)
```

---

## Module Structure

**Current Modules**:

**EdgeConnect** (`ai_api/edgeconnect/`):
- `bgp.py` (26 funcs, 1934 lines) - BGP + consolidated utilities
- `vrf.py` (17 funcs, 660 lines) - VRF, NAT, subnets
- `route_maps.py` (7 funcs, 383 lines)
- `local_subnets.py` (6 funcs, 350 lines) - Static routes
- `loopback.py` (6 funcs, 370 lines)
- `deployment.py` (3 funcs, 94 lines)

**GMS** (`ai_api/gms/`):
- `zones.py` (6 funcs, 280 lines)
- `overlays.py` (7 funcs, 310 lines) - BIO management
- `interface_labels.py` (6 funcs, 250 lines)

---

## Quick Commands

```bash
# Generate all EdgeConnect modules
python3 ai_api/utils/generate_edgeconnect_api_modules.py

# Specific tags
python3 ai_api/utils/generate_edgeconnect_api_modules.py --tags bgp,vrf,ospf

# Force regeneration (ignore cache)
python3 ai_api/utils/generate_edgeconnect_api_modules.py --force

# Incremental (fast, preserves consolidated functions)
python3 ai_api/utils/generate_edgeconnect_api_modules.py --incremental

# Validate without generating
python3 ai_api/utils/generate_edgeconnect_api_modules.py --validate-only
```
