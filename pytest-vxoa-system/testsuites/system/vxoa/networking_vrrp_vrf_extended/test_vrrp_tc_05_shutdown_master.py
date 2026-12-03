import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import re

pytestmark = [
    pytest.mark.networking_vrrp_vrf_extended,
    pytest.mark.test_vrrp_tc_05_shutdown_master
]
class testVrrpTc05ShutdownMaster(SystemVxoaVRRPVrfExtendedTemp, SystemVxoaVRFTemp, TestCase):
    """
    Shut down VRRP Master and verify ping to the new master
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
        self.segment_used = 'Red_src_0'

    def test_vrrp_tc_05_shutdown_master(self):

        self.step.genInfo("===========================================================================")
        self.step.genStep("TC 05: Shut down VRRP Master and verify ping to the new master")
        self.step.genInfo("===========================================================================")

        self.get_segment_kernal_name(self.spsessions[0])
        self.step.genStep("Shutdown the LAN0 interface of ECVa")
        self.spsessions[0].execute("interface lan0 shutdown")
        time.sleep(40)

        #B IS MASTER NOW
        self.verify_vrrp(self.tgc, self.spsessions[1])

        self.step.genStep("Un-Shut the LAN0 interface on ECVA.")
        self.spsessions[0].execute("no interface lan0 shutdown")
        self.spsessions[0].execute("show interface lan0")
        time.sleep(60)

    def tearDown(self):

        self.step.genInfo("===========================================================================")
        self.step.genStep("TC 05: Restore ECV-A as VRRP Master and verify ping ")
        self.step.genInfo("===========================================================================")

        self.configure_vrrp(self.vrrp_ip[0], self.ifaces[0], self.priority[2], self.auth_string[0], self.group[0],
                            self.sps[0])
        self.verify_vrrp(self.tgc, self.spsessions[0])



