import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_loopback_orch_temp import SystemVxoaIPv6SegmentationLoopbackOrchTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_loopback_orchestration,
    pytest.mark.test_00_ipv6_vrf_loopback_orchestration_setup
]
class test_00_ipv6_vrf_loopback_orchestration_setup(SystemVxoaIPv6SegmentationLoopbackOrchTemp,TestCase):
    """
    SPATMN-4054:
    Description:setup for IPv6 VRF loopback orchestration

    Supported Version:<redacted-ip>+
    Features: ipv6, loopback orchestration.
    testbed: sqa_auto24

    author: ddaneswari.

    steps:
        1. Enable VRF.
        2. Add Segments.
        3. Add zones
        4. Enable subnet sharing.
        5. Create Regions
        6. Apply same region to both the appliances.
        7. Create BIO and apply.
    """

    def test_00_ipv6_vrf_loopback_orchestration_setup(self):
        self.step.genStep('Enable VRF and Add segments')
        self.enable_vrf()
        self.add_segments(segments=self.all_segments)
        self.add_zones(zones=self.all_zones)
        self.step.genStep('Enable subnet sharing')
        self.enableSubnetSharing_vrf(self.sps)
        self.step.genStep('Create Regions and apply to appliances')
        self.removeRegions(self.regions)
        self.addRegions(self.regions)
        sp_reg = {self.sps[0]['name']: self.regions[0], self.sps[1]['name']: self.regions[0]}
        self.assignRegions(sp_reg)
        self.BIOdetail = {'name': "Catchall",
                          'wanPorts': {"primary": ["1"], "backup": []},
                          'boostTraffic': True,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": [ "local_breakout","backhaul_via_overlay"],
                                             "localBreakout": {"primary": [ "2","6"], "backup": []}},
                          'match': {
                              "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)

    def tearDown(self):
        pass