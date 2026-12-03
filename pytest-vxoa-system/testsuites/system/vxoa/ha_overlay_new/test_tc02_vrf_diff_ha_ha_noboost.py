import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_ha_vxoa_overlay_new_temp import SystemHAVXOAOverlayNewTemp


pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_vrf_mini_new,
    pytest.mark.test_tc02_vrf_diff_ha_ha_noboost
]
class TestVrfDiffHAHANoBoost(SystemHAVXOAOverlayNewTemp, TestCase):
    """
    VXOA-62955: Testcase for configure HA between two appliances using red and blue segment & verify HA functionality.
    author: mchavda
    Feature: edge ha with vrf
    """
    def init(self):
        self.bonding_policy = 1
        self.interfaces = [self.apply_vrf_interface2]
        self.red_vrfs = ["red"]
        self.blue_vrfs = ["blue"]
        self.zones = ["Default"]

    def test_tc02_vrf_diff_ha_ha_noboost(self):
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.red_vrfs,
                                           zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.red_vrfs,
                                           zones=self.zones)
        self.update_deployment_profile_vrf(self.sp3, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.blue_vrfs,
                                           zones=self.zones)
        self.restoreVRRPPriority()
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.red_vrfs[0],
                                   dst_segment=self.blue_vrfs[0], action="allow")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.blue_vrfs[0],
                                   dst_segment=self.red_vrfs[0], action="allow")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.red_vrfs[0],
                                   dst_segment="Default", action="allow")
        self.addIntersegment_DNAT(src_segment=self.red_vrfs[0], dst_segment=self.blue_vrfs[0], dst_ip=self.dnat_dest_ip2)
        self.addIntersegment_DNAT(src_segment=self.blue_vrfs[0], dst_segment=self.red_vrfs[0], dst_ip=self.dnat_dest_ip3)
        self.systemHAVXOAOverlayTemp()

    def before(self):
        time.sleep(60)

    def tearDown_Case(self):
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.red_vrfs[0],
                                   dst_segment=self.blue_vrfs[0], action="deny")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.blue_vrfs[0],
                                   dst_segment=self.red_vrfs[0], action="deny")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.red_vrfs[0],
                                   dst_segment="Default", action="deny")
        self.deleteIntersegment_DNAT('red')
        self.deleteIntersegment_DNAT('blue')




