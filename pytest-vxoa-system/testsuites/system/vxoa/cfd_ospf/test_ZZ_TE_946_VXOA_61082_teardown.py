import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_cfd,
    pytest.mark.test_ZZ_TE_946_VXOA_61082_teardown
]
class TestZZTE946VXOA61082Teardown(SystemVxoaOspfVrf, TestCase):
    """
        VXOA-62911: teardown file for OSPF rtmap verification testcases.
        author: rbaranwal
        Category/group: Routing
        Feature: OSPF
        CFD: TE-946 VXOA-61082: OSPF route map rule with "Deny" option is not working GMS-9.1.2.40029 VXOA-<redacted-ip>_91683
        Supported version: <redacted-ip>+
        test steps:
            1. Create and Apply BIO to both the appliances
            2. Enable subnet sharing on both the appliance
            3. Configure OSPF on VR
            4. Apply OSPF config on appliance
        """
    def init(self):
        self.default_rtmap_ospf = {"default_rtmap_to_ospf": {
            "map_type": "ospf-out", "prio": {
                "65515": {"set": {"action": "permit"},
                          "match": {"src_proto": "subshare"}, "comment": "", "gms_marked": False, "enabled": True},
                "65520": {"set": {"action": "deny"},
                          "match": {"src_proto": "local"}, "comment": "", "gms_marked": False, "enabled": True},
                "65535": {"set": {"action": "deny"},
                          "match": {"src_proto": "bgp"}, "comment": "", "gms_marked": False, "enabled": True}}}}

        self.BIO = self.drive_data["BIO"][0]
        self.vr_names = [self.tb_vrs[1]]  # using VR2
        self.vrs = createSpecificVRInfo(self.vr_names)

    def test_ZZ_TE_946_VXOA_61082_teardown(self):
        self.ConfigOSPF_rtmap(self.app_a, self.default_rtmap_ospf)
        self.removeBIO()
        self.step.genStep("Clear OSPF configuration on Appliance")
        self.disableOspf(self.app_a)
        self.step.genStep("Clear OSPF configuration on VR")
        self.removeOspfOnVRs()
