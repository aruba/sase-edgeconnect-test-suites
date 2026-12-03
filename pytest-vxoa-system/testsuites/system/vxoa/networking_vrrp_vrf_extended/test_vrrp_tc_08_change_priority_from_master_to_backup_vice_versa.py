import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import re

pytestmark = [
    pytest.mark.networking_vrrp_vrf_extended,
    pytest.mark.test_vrrp_tc_08_change_priority_from_master_to_backup_vice_versa
]
class testVrrpTc08ChangePriorityFromMasterToBackupViceVersa(SystemVxoaVRRPVrfExtendedTemp, SystemVxoaVRFTemp, TestCase):
    """
    Make Master transitions ECV-B----->ECV-A---->ECV-B--->ECV-A and verify vrrp
    author: Pavan
    """
    def setUp(self):
        self.vrf_init()
        self.default_list = ["Default", "Default", "Default", "Default"]
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        # AppA lan0 -Green, AppB lan0 -Green, AppC lan0 -Red ,AppD lan0 -Red
        self.segs = [self.all_segments[0], self.all_segments[0],self.all_segments[1],self.all_segments[1]]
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
        self.segment_used = 'Red_src_0'

    def test_vrrp_tc_08_change_priority_from_master_to_backup_vice_versa(self):

        self.step.genInfo("===========================================================================")
        self.step.genStep("TC 08:Move to non-default segment ecv-a & ecv-B [Red] , ecv-c &ecv-D [Green]")
        self.step.genInfo("===========================================================================")
        for app_index in range(4):
            self.update_deployment_profile_vrf(self.sps[app_index], label_update=True, zone_update=True,
                                               interfaces=[self.ifaces[app_index]],
                                               vrfs=[self.segs[app_index]],
                                               zones=[self.default_list[app_index]],
                                               labels=[self.all_lan_labels[0]])

        self.step.genInfo("================================================================================")
        self.step.genStep("TC 08:Make Master transitions ECV-B----->ECV-A---->ECV-B--->ECV-A and verify vrrp")
        self.step.genInfo("================================================================================")

        #B is master now
        self.step.genStep("TC 08: ECV-B as master by Changing prority -1 ")
        self.configure_vrrp(self.vrrp_ip[0], self.ifaces[0], self.priority[1], self.auth_string[0], self.group[0],self.sps[0])
        self.configure_vrrp(self.vrrp_ip[0], self.ifaces[0], self.priority[0], self.auth_string[0], self.group[0],self.sps[1])
        self.get_segment_kernal_name(self.spsessions[1])
        self.verify_vrrp(self.tgc, self.spsessions[1])

        # A is master now
        self.step.genStep("TC 08:Bring back ECV-A as master by Changing prority -2")
        self.configure_vrrp(self.vrrp_ip[0], self.ifaces[0], self.priority[0], self.auth_string[0], self.group[0], self.sps[0])
        self.configure_vrrp(self.vrrp_ip[0], self.ifaces[0], self.priority[1], self.auth_string[0], self.group[0], self.sps[1])
        self.get_segment_kernal_name(self.spsessions[0])
        self.verify_vrrp(self.tgc, self.spsessions[0])

        # B is master now
        self.step.genStep("TC 08: ECV-B as master by Changing prority -3")
        self.configure_vrrp(self.vrrp_ip[0], self.ifaces[0], self.priority[1], self.auth_string[0], self.group[0], self.sps[0])
        self.configure_vrrp(self.vrrp_ip[0], self.ifaces[0], self.priority[0], self.auth_string[0], self.group[0], self.sps[1])
        self.get_segment_kernal_name(self.spsessions[1])
        self.verify_vrrp(self.tgc, self.spsessions[1])

        # A is master now
        self.step.genStep("TC 08:Bring back ECV-A as master by Changing prority -4")
        self.configure_vrrp(self.vrrp_ip[0], self.ifaces[0], self.priority[0], self.auth_string[0], self.group[0], self.sps[0])
        self.configure_vrrp(self.vrrp_ip[0], self.ifaces[0], self.priority[1], self.auth_string[0], self.group[0], self.sps[1])
        self.get_segment_kernal_name(self.spsessions[0])
        self.verify_vrrp(self.tgc, self.spsessions[0])

    def tearDown(self):

        try:
            self.step.genStep("Tear Down ")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
