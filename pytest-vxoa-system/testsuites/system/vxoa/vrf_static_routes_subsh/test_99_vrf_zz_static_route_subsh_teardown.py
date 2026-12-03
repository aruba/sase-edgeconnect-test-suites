import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_99_vrf_zz_static_route_subsh_teardown
]
class Test99VrfZzStaticRouteSubshTeardown(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Testcase to cleanup base config after vrf support for static routes and subnet sharing feature test.
    VXOA-56441	Testcase to cleanup base config after vrf support for static routes and subnet sharing feature test
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """

    def init(self):
        pass

    def test_99_vrf_zz_static_route_subsh_teardown(self):
        for i in range(len(self.sps)):
            if self.sps[i]['name'] == self.sp1_name:
                self.sp1 = self.sps[i]
            elif self.sps[i]['name'] == self.sp2_name:
                self.sp2 = self.sps[i]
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
