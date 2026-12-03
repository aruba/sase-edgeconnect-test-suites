import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_ntp,
    pytest.mark.test_135_mgmt_svcs_ntp_interfaces_same_zones
]
class TestMgmtSvcsNTPInterfacesSameZones(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-60344: Testcase to Verify ntp with interfaces configured in same zone.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']
        self.interfaces = [self.dep_interfaces[1]]
        self.zones = [self.all_zones[0]]
        self.vrfs = [self.all_segments[0]]


    def test_135_mgmt_svcs_ntp_interfaces_same_zones(self):
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.interfaces[0]], only_vrf_update=True,
                                           vrfs=[self.vrfs[0]], zones=[self.zones[0]])
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.interfaces[0]], only_vrf_update=True,
                                           vrfs=[self.vrfs[0]], zones=[self.zones[0]])
        self.updateMGMTServices(self.sp1['name'], ntpd=self.interfaces[0])
        self.process_ipaddr = self.spb_lan0
        self.process_port = '123'
        resp = self.getNTPdetails(self.sp1)
        self.origNTP, self.origDatetime, self.origzone = str(resp[0]), str(resp[1]), str(resp[2])

        # Configure ntp on tgb management ip
        assert_false(self.verifyNTPMgmtSvc(self.sp1, self.tg_server['mgmt_addr'], verify_flow=False))

        # Configure ntp via lan0 interface, configure tgb-eth1 as ntp ip
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.local_tg1_dpip))

        #Configure ntp via wan0 interface, configure tgd-eth1 as ntp ip
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.remote_tg1_dpip))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], ntpd="any")
        self.configureNTP(self.sp1, self.origNTP, self.origDatetime, self.origzone)

