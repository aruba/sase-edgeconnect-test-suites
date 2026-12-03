import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import re

pytestmark = [
    pytest.mark.networking_vrrp_vrf_extended,
    pytest.mark.test_vrrp_tc_04_ping_vrf_vrrp_ip
]
class testVrrpTc04PingVrfVrrpIp(SystemVxoaVRRPVrfExtendedTemp,SystemVxoaVRFTemp,TestCase):
    """
    VXOA-61188 ping to the VRRP IP doesn't get reclassified after failback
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

    def test_vrrp_tc_04_ping_vrf_vrrp_ip(self):

        self.step.genInfo("===========================================================================")
        self.step.genStep("TC 04: Ping tg-c [Segment Red] to vrrp IP [Segment Green] -- VXOA-61188")
        self.step.genInfo("===========================================================================")
        '''
        This testcase might fail due to JIRA VXOA-61837
        '''
        self.get_segment_kernal_name(self.spsessions[0])
        # try:
        self.verify_vrrp(self.tgc, self.spsessions[0])
        # except Exception as e:
        #     self.step.genWarning("Exception: %s" % e)


    def tearDown(self):

        try:
            self.step.genStep("Tear Down ")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
