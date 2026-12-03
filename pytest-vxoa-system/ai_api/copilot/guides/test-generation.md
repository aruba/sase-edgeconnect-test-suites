# Test Generation Guide

## 🔴 MANDATORY PRE-GENERATION WORKFLOW

**When user says `[TEST]` - Execute these steps IN ORDER:**

### Step 0: Check API Dependencies (REQUIRED)
```
✅ Analyze test requirements
✅ Check if required API modules exist
❌ If APIs MISSING: Warn and offer to generate them first
✅ If APIs EXIST: Proceed to Step 1
```

**Example Dependency Check**:
```
User: [TEST] - create test for BGP VRF setup

Check:
✅ ai_api/edgeconnect/bgp.py - Found
✅ ai_api/edgeconnect/vrf.py - Found
✅ ai_api/gms/zones.py - Found
→ Proceed to Step 1
```

### Step 1: Prompt for Metadata (REQUIRED)
```
Ask user:
1. Author (username) - optional
2. Supported version - optional
3. Feature (auto-detect from request)
4. Category/Group (ask user, auto-fill if empty based on Feature)
5. Suite location (existing or new)
6. Testbed (from pytest-tools-lib/testbed_json/testbed_files/)
```

### Step 2: Load Testbed Context
```
✅ Load testbed JSON
✅ Extract topology (appliances, routers, TGs)
✅ Check suite location
```

### Step 3: Generate Test
```
✅ PEP 8: CapWords classes, snake_case functions
✅ Pytest markers (feature + specific test)
✅ Comprehensive docstring
✅ Use f-strings (NO .format())
✅ 4-space indentation
```

### Step 4: Self-Validation
```
Before showing:
✅ Syntax valid
✅ Class/function naming correct
✅ Markers present
✅ Docstring complete
✅ f-strings only
```

---

## Test File Naming

### Feature Tests
```
testsuites/system/vxoa/{feature_name}/
├── test_00_aa_setup_{feature}.py        # Setup (runs first)
├── test_01_{description}.py             # Test cases
├── test_02_{description}.py
└── test_zz_teardown_{feature}.py        # Cleanup (runs last)
```

**Examples**:
- `test_00_aa_setup_bgp_ospf_neighbor_scale.py`
- `test_01_bgp_10_peers_ospf_10_peers.py`
- `test_zz_teardown_bgp_ospf_neighbor_scale.py`

### CFD (Customer Found Defect) Tests
```
Format: test_CFD_TE_{id}_{description}.py

Examples:
- test_CFD_TE_1276_application_definitions_edit.py
- test_CFD_TE_5678_route_map_prefix_match_deny.py
```

---

## Class Structure

```python
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_bgp_vrf_setup,  # Feature marker
    pytest.mark.test_00_aa_setup_bgp_vrf   # Specific test marker
]

class Test00AaSetupBgpVrf(TestCase):
    """
    Setup test for BGP VRF test suite.
    
    Test steps:
        1. Configure VRF segments (Red, Green)
        2. Update deployment profiles
        3. Create Business Intent Overlays
    
    Author: npadala
    Category/Group: Routing
    Feature: BGP VRF
    Supported version: <redacted-ip> and above
    """
    
    def setUp(self):
        """Initialize test environment."""
        self.testbed = ApMgmGlobals().getTestbed()
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        
        self.sps = self.testbed.SPs()
        self.ecva = self.sps[0]  # Use descriptive names
        self.ecvb = self.sps[1]
    
    def init(self):
        """Initialize test-specific data from drive data."""
        # 🔴 CRITICAL: drive_data ALWAYS returns lists, even for single values!
        self.segments = self.drive_data['segments']  # ['Red', 'Green']
        self.bio_name = self.drive_data['BIO'][0]    # Must access [0]!
        
        # Integer conversion - MUST access [0] first!
        self.hub_ix = int(self.drive_data['hub_index'][0])
    
    def test_00_aa_setup_bgp_vrf(self):
        """Execute setup configuration."""
        self.step.genStep("Configure VRF segments")
        # Test implementation
```

---

## Naming Conventions

**Class Name**: CapWords (convert snake_case to CamelCase)
```python
# File: test_00_aa_setup_bgp_vrf.py
# Class: Test00AaSetupBgpVrf  ✅

# File: test_CFD_TE_1276_application_edit.py
# Class: TestCfdTe1276ApplicationEdit  ✅
```

**Function Name**: Must match file name (snake_case with `test_` prefix)
```python
# File: test_00_aa_setup_bgp_vrf.py
def test_00_aa_setup_bgp_vrf(self):  ✅

# File: test_bgp_10_peers_default_segment.py
def test_bgp_10_peers_default_segment(self):  ✅
```

---

## Framework Initialization

**CRITICAL**: Manual initialization required (no automatic testbed)

```python
from api.common.globals import ApMgmGlobals

def setUp(self):
    """Initialize test environment."""
    # REQUIRED pattern
    self.testbed = ApMgmGlobals().getTestbed()
    self.step = StepGenerator(self.__class__.__doc__)
    self.drive_data = LoadDriveData.getDriveData(
        os.path.dirname(sys.modules[self.__class__.__module__]__file__) + "/drivedata.csv")
    
    # Get components
    self.sps = self.testbed.SPs()
    self.vrs = self.testbed.VRs()
    self.gms = self.testbed.GMSs()[0]
    
    # Use descriptive names (strip testbed prefix)
    self.ecva = self.sps[0]  # autovrf4-ecva → ecva
    self.ecvb = self.sps[1]  # autovrf4-ecvb → ecvb
```

---

## drivedata.csv Format (CRITICAL)

**✅ CORRECT Format** (Simple CSV):
```csv
segments,Red,Green
bio_name,Catchall
hub_index,0
spoke1_index,1
ecva_interfaces,wan0,wan1,lan0,lan1
ecva_labels,MPLS1,INET1,NoLabel,NoLabel
ecva_segments,Default,Default,Red,Green
```

**Access Pattern**:
```python
# 🔴 CRITICAL: LoadDriveData ALWAYS returns lists!
self.segments = self.drive_data['segments']  # ['Red', 'Green']
self.bio_name = self.drive_data['BIO'][0]    # MUST use [0]!

# Integer conversion - MUST access [0] first!
hub_ix = int(self.drive_data['hub_index'][0])  # ✅ CORRECT
hub_ix = int(self.drive_data['hub_index'])     # ❌ TypeError!
```

**Per-Appliance Structure** (NEW STANDARD 2025):
```csv
# VRF segments (Default always exists)
segments,Red,Green

# ECVA deployment
ecva_interfaces,wan0,wan1,wan2,lan0,lan1
ecva_labels,MPLS1,INET1,MPLS2,NoLabel,NoLabel
ecva_segments,Default,Default,Default,Red,Green
ecva_zones,Default,Default,Default,Default,Default

# ECVB deployment
ecvb_interfaces,wan0,wan1,lan0,lan1
ecvb_labels,MPLS1,INET1,NoLabel,NoLabel
ecvb_segments,Default,Default,Default,Red
ecvb_zones,Default,Default,Default,Default
```

---

## Pytest Markers (REQUIRED)

**Two markers minimum**:
```python
pytestmark = [
    pytest.mark.systemtest_bgp_vrf_setup,  # Feature marker
    pytest.mark.test_00_aa_setup_bgp_vrf   # Specific test marker
]

# Run specific test
# pytest -m systemtest_bgp_vrf_setup

# Run all BGP VRF tests
# pytest -m bgp_vrf
```

---

## Step Logging (REQUIRED)

**Use self.step.genStep() for EVERY major step**:
```python
def test_bgp_configuration(self):
    self.step.genStep("Configure BGP on ECVA")
    configure_bgp_system(self.ecva, local_as=100, router_id="<redacted-ip>")
    
    self.step.genStep("Add BGP neighbors")
    add_bgp_neighbor(self.ecva, neighbor_ip="<redacted-ip>", remote_as=200)
    
    self.step.genStep("Validate BGP status")
    # Validation logic
```

**Benefits**:
- Easy log searching
- Test step traceability
- Failure point identification

---

## Component Naming (CRITICAL)

**Use descriptive names from testbed JSON** (strip prefix, lowercase):

```python
# ✅ CORRECT
self.ecva = self.sps[0]  # autovrf4-ecva → ecva
self.ecvb = self.sps[1]  # autovrf4-ecvb → ecvb
self.vr1 = self.vrs[0]   # VR1 → vr1

# ❌ WRONG (Generic names)
self.sp_a = self.sps[0]      # Not descriptive
self.vr_peer1 = self.vrs[0]  # Doesn't match topology
```

---

## Name-to-ID Conversion

**Pattern**: Test drive data uses names, APIs need IDs

```python
from ai_api.edgeconnect.vrf import get_segment_id, get_segment_ids
from ai_api.gms.zones import get_zone_id_by_name, get_zone_ids_for_segments
from ai_api.gms.interface_labels import get_wan_label_ids

# Segments
segment_names = ["Red", "Green"]
segment_ids = get_segment_ids(segment_names)  # [2, 3]

# Zones (SEGMENT-SPECIFIC!)
zone_names = ["TRUSTED", "UNTRUSTED"]
segment_names = ["Red", "Green"]
zone_ids = get_zone_ids_for_segments(zone_names, segment_names)  # [5, 8]

# Labels
wan_labels = ["MPLS1", "INET1"]
label_ids = get_wan_label_ids(wan_labels)  # [10, 11]
```

**🔴 CRITICAL**: Zone IDs are segment-specific!
```python
zone_id_red = get_zone_id_by_name("TRUSTED", "Red")     # → 5
zone_id_blue = get_zone_id_by_name("TRUSTED", "Blue")   # → 12
# Same zone name, different IDs!
```

---

## Auto-Reject Patterns

**Copilot MUST auto-regenerate if test contains ANY of these**:

| Pattern | Issue |
|---------|-------|
| Non-CapWords class | `class test_bgp_vrf(TestCase):` |
| Non-snake_case function | `def testBgpConfiguration(self):` |
| Missing `test_` prefix | `def bgp_configuration(self):` |
| Missing markers | No `pytestmark` defined |
| `.format()` strings | Use f-strings |
| Missing `self.step.genStep()` | Logs unusable |
| Generic names | `self.sp_a`, `self.sp_b` |
| Missing metadata | No Author/Category/Feature |
| Missing API modules | Test needs APIs that don't exist |

---

## Test Docstring (REQUIRED)

```python
"""
Test description.

Test steps:
    1. First step
    2. Second step
    3. Third step

Author: npadala
Category/Group: Routing
Feature: BGP VRF
Supported version: <redacted-ip> and above
"""
```

**Metadata Fields**:
- **Author**: Username (optional)
- **Category/Group**: Asked from user, auto-filled if empty
- **Feature**: Auto-detected from request
- **Supported version**: Optional

---

## Category Mapping (Auto-Fill)

| Feature Keywords | Category |
|------------------|----------|
| QoS, DRC, Traffic Class | QoS |
| BGP, OSPF, Routing | Routing |
| VPN, IPsec, Tunnel | VPN |
| Firewall, Security, Zone | Security |
| Traffic, WAN, Optimization | Traffic Engineering |
| VRF, Segment | Routing |
| Deployment, Interface | Configuration |
| Overlay, BIO | Traffic Engineering |

---

## Complete Test Example

```python
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_bgp_vrf_setup,
    pytest.mark.test_00_aa_setup_bgp_vrf
]

class Test00AaSetupBgpVrf(TestCase):
    """
    Setup test for BGP VRF test suite.
    
    Test steps:
        1. Configure VRF segments (Red, Green)
        2. Set interface labels
        3. Update deployment profiles
        4. Create Business Intent Overlays
    
    Author: npadala
    Category/Group: Routing
    Feature: BGP VRF
    Supported version: <redacted-ip> and above
    """
    
    def setUp(self):
        """Initialize test environment."""
        self.testbed = ApMgmGlobals().getTestbed()
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        
        self.sps = self.testbed.SPs()
        self.ecva = self.sps[0]
        self.ecvb = self.sps[1]
    
    def init(self):
        """Initialize test data."""
        self.segments = self.drive_data['segments']
        self.bio_name = self.drive_data['bio_name'][0]
        self.ecva_interfaces = self.drive_data['ecva_interfaces']
        self.ecva_labels = self.drive_data['ecva_labels']
        self.ecva_segments = self.drive_data['ecva_segments']
    
    def test_00_aa_setup_bgp_vrf(self):
        """Execute setup configuration."""
        from ai_api.edgeconnect.vrf import enable_vrf, add_segments
        from ai_api.gms.zones import add_zones
        from ai_api.gms.overlays import create_catchall_bio
        
        self.step.genStep("Enable VRF on appliances")
        enable_vrf([self.ecva, self.ecvb])
        
        self.step.genStep("Add VRF segments")
        add_segments([self.ecva, self.ecvb], self.segments)
        
        self.step.genStep("Create zones via Orchestrator")
        add_zones(["TRUSTED", "UNTRUSTED"])  # Propagates to all appliances
        
        self.step.genStep("Create Business Intent Overlay")
        create_catchall_bio(self.bio_name)
```

---

## Common Dependencies by Feature

| Feature | EdgeConnect APIs | GMS APIs |
|---------|-----------------|----------|
| BGP | bgp.py, vrf.py | zones.py, overlays.py |
| OSPF | ospf.py, vrf.py | zones.py, overlays.py |
| Static Routes | local_subnets.py, vrf.py | zones.py |
| VRF | vrf.py, vrf_zones_map.py | zones.py |
| Loopback | loopback.py, vrf.py | - |
| Deployment | deployment.py, interface_labels.py | interface_labels.py, zones.py |
| BIO/Overlays | - | overlays.py, overlay_association.py |

---

## Quick Reference

**Test Execution** (launch.json):
```json
{
    "type": "debugpy",
    "program": "${workspaceFolder}/run_tests.py",
    "args": "-m systemtest_bgp_vrf",
    "env": {
        "PYTHONPATH": "/path/to/pytest-tools-lib/",
        "PYUNIT_TESTBED": "autovrf4"
    }
}
```

**Common Imports**:
```python
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.globals import ApMgmGlobals
from ai_api.edgeconnect.vrf import add_segments, get_segment_ids
from ai_api.gms.zones import add_zones, get_zone_ids_for_segments
from ai_api.gms.interface_labels import get_wan_label_ids
```
