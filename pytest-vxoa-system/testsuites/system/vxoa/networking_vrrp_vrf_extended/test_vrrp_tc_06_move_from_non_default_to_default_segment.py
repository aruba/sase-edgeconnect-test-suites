import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import re

pytestmark = [
    pytest.mark.networking_vrrp_vrf_extended,
    pytest.mark.test_vrrp_tc_06_move_from_non_default_to_default_segment
]
class testVrrpTc06MoveFromNonDefaultToDefaultSegment(SystemVxoaVRRPVrfExtendedTemp, SystemVxoaVRFTemp, TestCase):
    """
    Bring it to default Segment from non-default segment and verify ping vrrp
    author: Pavan
    """
    def setUp(self):
        self.vrf_init()
        self.default_list = ["Default", "Default", "Default", "Default"]
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.segs = [self.all_segments[1], self.all_segments[1],self.all_segments[0],self.all_segments[0]]
        self.ifaces = self.drive_data['lan_ifaces']
        self.tgs_ip_to_add_dnat_rule = self.drive_data["tgs_ip"]
        #vrrp
        self.priority = self.drive_data['priority']
        self.vrrp_ip = self.drive_data['vrrp_ip']
        self.auth_string = self.drive_data['auth_string']
        self.group = self.drive_data['group']
        self.vrrp_broadcast_ip = self.drive_data['vrrp_broadcast_ip']
        self.vrrp_diff_subnet_ip = self.drive_data['vrrp_diff_subnet_ip']
        #tg
        self.tgs = createSpecificTgInfos(["tga", "tgc"], params_match_rule='full')
        self.tga = self.tgs[0]
        self.tgc = self.tgs[1]
        self.segment_used='Default'


    def test_vrrp_tc_06_move_from_non_default_to_default_segment(self):

        self.step.genInfo("===========================================================================")
        self.step.genStep("TC 06: Bring it to default Segment ")
        self.step.genInfo("===========================================================================")
        self.get_segment_kernal_name(self.spsessions[0])
        for app_index in range(4):
            self.update_deployment_profile_vrf(self.sps[app_index], label_update=True, zone_update=True,
                                               interfaces=[self.ifaces[app_index]],
                                               vrfs=[self.default_list[app_index]],
                                               zones=[self.default_list[app_index]],
                                               labels=[self.all_lan_labels[0]])
        time.sleep(30)

        self.step.genInfo("===========================================================================")
        self.step.genStep("TC 06:Verify Ping in default Segment ")
        self.step.genInfo("===========================================================================")
        # try:
        self.configure_vrrp(self.vrrp_ip[0], self.ifaces[0], self.priority[0], self.auth_string[0], self.group[0],
                            self.sps[0])
        self.configure_vrrp(self.vrrp_ip[0], self.ifaces[0], self.priority[0], self.auth_string[0], self.group[0],
                            self.sps[1])
        time.sleep(60)
        self.verify_vrrp(self.tgc, self.spsessions[0])

    def tearDown(self):
        try:
            self.step.genStep("Tear Down ")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
