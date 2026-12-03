import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_bfd,
    pytest.mark.test_zz_99_bfd_teardown
]
class TestZz99BfdTeardown(SystemVxoaVrfBfdTemp, TestCase):
    """
    Testcase to cleanup base config after bfd testcase run.
    VXOA-xxxxx Testcase to cleanup base config after bfd testcase run
    Keywords: BFD Teardown, BFD Cleanup
    author: lab_user
    """

    def init(self):
        pass

    def test_zz_99_bfd_teardown(self):
        for sp in self.sps:
            interfaces = self.interfaces[sp['name']]
            vrfs = ["Default"] * len(interfaces)
            self.update_deployment_profile_vrf(sp, interfaces=interfaces, all_update=False, vrfs=vrfs,
                                               label_update=False, zone_update=False, fwmode_update=False)
        self.delete_segments() 
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.step.genStep("Unconfigure loopback interfaces on VRs")
        for i in range(len(self.vrs)):
            cmd_list = ['conf t', "no interface lo0", "no interface lo1", "no interface lo2", "no interface lo3",
                        "no interface lo4", "end"]
            self.config_vr(self.vrs[i]['vr_sess'], cmd_list=cmd_list)

        self.step.genStep("Delete loopback interfaces from appliance")
        for lbk in ["lo0", "lo1", "lo2"]:
            self.delete_loopback_on_sp(self.sp1, loopback_name=lbk)

        self.step.genStep("Remove any stale ospf and bgp processes from VRs")
        for i in range(3):
            self.unconfig_ospf_vr(self.vrs[i]['vr_sess'])
            self.unconfig_bgp_on_vr(self.vrs[i]['vr_sess'])
