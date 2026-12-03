import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bfd_bgp_ospf_neighbor_scale,
    pytest.mark.test_zz_teardown_bfd_bgp_ospf_neighbor_scale
]
class TestZzTeardownBfdBgpOspfNeighborScale(SystemVxoaBfdBgpOspfNeighborScaleTemp, TestCase):
    """
    Teardown testcase for BGP, OSPF neighbor scale to 64 peers with BFD.

    Test steps:
        1. Restore default subsh route map
        2. Remove sub-interfaces.
        3. Delete segments.
        4. Disable segmentation.
        5. Remove overlays.
        6. Disable BFD globally on Default segment

    author: lab_user
    Category/group: Routing
    Feature: BGP, OSPF neighbor scale with BFD
    Supported version: <redacted-ip> and above
    """
    def init(self):
        pass

    def test_zz_teardown_bfd_bgp_ospf_neighbor_scale(self):
        self.step.genStep('Deny ospf and bgp on the route map %s on the appliance %s.' % (self.default_subsh_rtmap, self.sp_b['name']))
        rt_maps = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.sp_b)
        rt_maps[self.default_subsh_rtmap]['prio'][self.drive_data["default_subsh_rtmap_prio"][1]]['set']['action'] = "deny"
        rt_maps[self.default_subsh_rtmap]['prio'][self.drive_data["default_subsh_rtmap_prio"][2]]['set']['action'] = "deny"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, rt_maps, self.sp_b)

        self.__removeSubInterfaces()
        self.step.genStep('Delete segments and BIO')
        self.delete_segments()
        self.disable_vrf()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.enable_bfd_globally(self.sp_b, segment=self.default_segment, enable=False)

    def __removeSubInterfaces(self):
        dep_profile = applianceGetBySp(RestURL.DEPLOYMENT, self.sp_b)
        loop_cnt = 0
        for intf_data in dep_profile['modeIfs']:
            if intf_data['ifName'] == self.ecvb_lan_intfs[0]:
                intf_info = copy.deepcopy(intf_data['applianceIPs'])
                for intf in intf_info:
                    if intf['ip'] != self.ecvb_lan_ips[0]:
                        dep_profile['modeIfs'][loop_cnt]['applianceIPs'].remove(intf)
            loop_cnt += 1

        self.step.genStep("Removing the sub-interfaces with vlan ids %s on %s interface on %s" % (self.ecvb_lan0_vlan_ids, self.ecvb_lan_intfs[0], self.sp_b['name']))
        appliancePostBySp(RestURL.DEPLOYMENT, dep_profile, self.sp_b)

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
