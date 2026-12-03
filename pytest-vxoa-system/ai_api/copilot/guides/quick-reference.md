# Quick Reference Cheat Sheet

## Activation Triggers

| Keyword | Context | Action |
|---------|---------|--------|
| `[API]` | API Generation | Ask 3 questions → run generator |
| `[TEST]` | Test Generation | Check dependencies → prompt metadata → generate test |

---

## API Generation

### Quick Commands
```bash
# Generate all EdgeConnect APIs (with caching)
python3 ai_api/utils/generate_edgeconnect_api_modules.py

# Specific tags
python3 ai_api/utils/generate_edgeconnect_api_modules.py --tags bgp,vrf,ospf

# Force regeneration (ignore cache)
python3 ai_api/utils/generate_edgeconnect_api_modules.py --force

# Incremental (6x faster, preserves consolidated functions)
python3 ai_api/utils/generate_edgeconnect_api_modules.py --incremental

# Download fresh OpenAPI spec
python3 ai_api/utils/download_swagger_edgeconnect.py --testbed autovrf4
```

### Module Organization
```
OpenAPI tag: "bgp"         → ai_api/edgeconnect/bgp.py
OpenAPI tag: "routeMaps"   → ai_api/edgeconnect/route_maps.py
OpenAPI tag: "zones"       → ai_api/gms/zones.py
```

### Function Template
```python
def add_bgp_neighbor(
    appliance: dict,
    neighbor_ip: str,
    remote_as: int,
    local_interface: str,
    hold_time: int = 180
) -> dict:
    """
    Add BGP neighbor.
    
    Args:
        appliance: Appliance dict object
        neighbor_ip: IP address of peer
        remote_as: Remote AS number
    
    Returns:
        dict: API response
    
    Example:
        >>> add_bgp_neighbor(ecva, "<redacted-ip>", 65100, "wan0")
    """
    config = {
        "self": neighbor_ip,
        "remote_as": remote_as,
        "lcl_interface": local_interface,
        "hold": hold_time
    }
    url = RestURL.BGP_CONFIG_NEIGHBOR
    return appliancePostBySp(url, {neighbor_ip: config}, appliance)
```

---

## Test Generation

### Test File Template
```python
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_bgp_vrf,
    pytest.mark.test_00_aa_setup_bgp_vrf
]

class Test00AaSetupBgpVrf(TestCase):
    """
    Setup test for BGP VRF.
    
    Test steps:
        1. Configure VRF segments
        2. Update deployment
    
    Author: username
    Category/Group: Routing
    Feature: BGP VRF
    Supported version: <redacted-ip> and above
    """
    
    def setUp(self):
        self.testbed = ApMgmGlobals().getTestbed()
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        
        self.sps = self.testbed.SPs()
        self.ecva = self.sps[0]
        self.ecvb = self.sps[1]
    
    def init(self):
        # CRITICAL: drive_data ALWAYS returns lists!
        self.segments = self.drive_data['segments']
        self.bio_name = self.drive_data['BIO'][0]  # Must use [0]!
    
    def test_00_aa_setup_bgp_vrf(self):
        self.step.genStep("Configure VRF segments")
        # Implementation
```

### drivedata.csv Format
```csv
segments,Red,Green
bio_name,Catchall
hub_index,0
ecva_interfaces,wan0,wan1,lan0,lan1
ecva_labels,MPLS1,INET1,NoLabel,NoLabel
ecva_segments,Default,Default,Red,Green
```

**Access Pattern**:
```python
# Lists (even single values!)
segments = self.drive_data['segments']  # ['Red', 'Green']
bio_name = self.drive_data['BIO'][0]    # MUST use [0]!

# Integer conversion
hub_ix = int(self.drive_data['hub_index'][0])  # ✅ CORRECT
```

---

## PEP 8 Essentials

### String Formatting
```python
# ✅ CORRECT - f-strings only
message = f"Configure BGP on {appliance['name']}"
log = f"Phase {phase}: Metric {old} → {new}"

# ❌ WRONG
message = "Configure BGP on {}".format(appliance['name'])
```

### Naming
```python
# ✅ CORRECT
def get_bgp_neighbors(self) -> dict:        # snake_case function
    segment_id = 2                           # snake_case variable
    MAX_RETRIES = 5                          # UPPER_CASE constant
    
class BgpConfiguration:                      # CapWords class
    pass
```

### Type Hints (REQUIRED)
```python
def add_neighbor(
    appliance: dict,
    neighbor_ip: str,
    remote_as: int,
    enable: bool = True,
    password: Optional[str] = None
) -> dict:
    pass
```

---

## Common Imports

### API Functions
```python
# VRF
from ai_api.edgeconnect.vrf import enable_vrf, add_segments, get_segment_ids

# BGP
from ai_api.edgeconnect.bgp import configure_bgp_system, add_bgp_neighbor

# Static Routes
from ai_api.edgeconnect.local_subnets import addStaticRoute, deleteAllStaticRoutes

# Zones
from ai_api.gms.zones import add_zones, get_zone_ids_for_segments

# Labels
from ai_api.gms.interface_labels import get_wan_label_ids

# Overlays
from ai_api.gms.overlays import create_catchall_bio
```

### Framework
```python
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.globals import ApMgmGlobals
from api.common.appliancecli import ApplianceSession, applianceCliToShell
from api.common.appliancerestsession import RestURL, applianceGetBySp, appliancePostBySp
```

---

## Session Patterns

### ApplianceSession
```python
# CLI mode (default)
self.spsessions = [ApplianceSession(x) for x in self.sps]
version = self.spsessions[0].execute("show version")

# Shell mode
applianceCliToShell(self.spsessions[0])
self.spsessions[0].execute("iperf -s &")
```

### VR Configuration
```python
# Template method
self.ConfigVR(['router bgp 200', 'end'], VR=self.vrs[0])

# Direct
self.vrs[0]['vr_sess'].execute('config terminal')
self.vrs[0]['vr_sess'].execute('router bgp 200')
```

### Traffic Generation
```python
# TG sessions (NOTE: Use "tgsess" key!)
self.tgs = createTgSessions(['tga1', 'tga2'])
self.tgs[0]["tgsess"].execute("iperf -s &")

# iperf helper (duration in MINUTES!)
sendTrafficsOnPortsByIperf(server_tg, client_tg, ["5001"], protocol='tcp', duration=3)
abortSendTrafficsByIperf(server_tg, client_tg)
```

---

## Name-to-ID Conversion

```python
# Segments
from ai_api.edgeconnect.vrf import get_segment_ids
segment_ids = get_segment_ids(["Red", "Green"])  # [2, 3]

# Zones (SEGMENT-SPECIFIC!)
from ai_api.gms.zones import get_zone_ids_for_segments
zone_ids = get_zone_ids_for_segments(
    ["TRUSTED", "UNTRUSTED"],
    ["Red", "Green"]
)  # [5, 8] - different IDs per segment!

# Labels
from ai_api.gms.interface_labels import get_wan_label_ids
label_ids = get_wan_label_ids(["MPLS1", "INET1"])  # [10, 11]
```

---

## Validation Checklists

### API Function
✅ f-strings (no `.format()`)
✅ snake_case function name
✅ Type hints on ALL parameters
✅ Return type annotation
✅ 5-section docstring
✅ Uses RestURL constants
✅ Uses framework helpers (applianceGetBySp, etc.)

### Test Case
✅ CapWords class name
✅ snake_case test function (with `test_` prefix)
✅ Pytest markers (2 minimum)
✅ Docstring with metadata
✅ f-strings only
✅ `self.step.genStep()` for major steps
✅ Descriptive component names (ecva, ecvb, not sp_a, sp_b)

---

## Common Defaults

```python
# BGP
hold_time: int = 180
keepalive: int = 60
password: str = ""
enable: bool = True

# OSPF
hello_interval: int = 10
dead_interval: int = 40
priority: int = 1

# General
enabled: bool = True
description: str = ""
```

---

## Auto-Reject Patterns

**Copilot MUST auto-regenerate if code contains:**
- Random numbers in names (`add_neighbor262567`)
- `.format()` or `%` formatting
- camelCase function names (should be snake_case)
- Missing type hints
- Missing docstrings
- Generic `data: dict` parameter (for simple endpoints)
- Hardcoded URLs (not using RestURL)
- Missing pytest markers (tests only)

---

## Project File Locations

```
pytest-vxoa-system_path/
├── ai_api/
│   ├── api_specs/
│   │   ├── edgeconnect_openapi_spec.json
│   │   └── orchestrator_openapi_spec.json
│   ├── utils/
│   │   ├── generate_edgeconnect_api_modules.py
│   │   ├── generate_gms_api_modules.py
│   │   ├── download_swagger_edgeconnect.py
│   │   └── download_swagger_gms.py
│   ├── edgeconnect/
│   │   ├── bgp.py
│   │   ├── vrf.py
│   │   └── ...
│   └── gms/
│       ├── zones.py
│       ├── overlays.py
│       └── ...
└── testsuites/system/vxoa/
    └── {feature_name}/
        ├── drivedata.csv
        ├── test_00_aa_setup_{feature}.py
        └── test_zz_teardown_{feature}.py

pytest-tools-lib/
├── testbed_json/testbed_files/
│   ├── autovrf4.json
│   └── sqabgp3_testbed.json
└── ...
```

---

## Useful Commands

```bash
# Check file line count
wc -l file.py

# Search for function
grep -n "def function_name" file.py

# Find all OpenAPI tags
jq '[.paths[][].tags[]?] | unique' api_specs/edgeconnect_openapi_spec.json

# Run specific test
pytest -m systemtest_bgp_vrf

# Activate venv
source /home/jenkins/git/venv_pytest_python_3.8/bin/activate
```
