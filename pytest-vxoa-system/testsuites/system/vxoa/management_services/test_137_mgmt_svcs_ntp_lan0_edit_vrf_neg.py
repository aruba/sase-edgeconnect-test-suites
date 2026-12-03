import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_ntp,
    pytest.mark.test_137_mgmt_svcs_ntp_lan0_edit_vrf_neg
]
class TestMgmtSvcsNTPLan0EditVrfNeg(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-60346: Testcase to Verify ntp with changing the VRF on the interface it was assigned.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']

    def test_137_mgmt_svcs_ntp_lan0_edit_vrf_neg(self):
        self.updateMGMTServices(self.sp1['name'], ntpd=self.dep_interfaces[1])
        self.process_ipaddr = self.spb_lan0
        self.process_port = '123'
        resp = self.getNTPdetails(self.sp1)
        self.origNTP, self.origDatetime, self.origzone = str(resp[0]), str(resp[1]), str(resp[2])

        # Configure ntp on tgb management ip
        assert_false(self.verifyNTPMgmtSvc(self.sp1, self.tg_server['mgmt_addr'], verify_flow=False))


        # Configure ntp via lan0 interface, configure tgb-eth1 as ntp ip
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.remote_tg1_dpip))

        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]], vrfs=["Default"],
                                           only_vrf_update=True)
        time.sleep(60)

        assert_false(self.verifyNTPMgmtSvc(self.sp1, self.remote_tg1_dpip, verify_flow=False))

        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)
        time.sleep(60)
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.remote_tg1_dpip))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], ntpd="any")
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)
        self.configureNTP(self.sp1, self.origNTP, self.origDatetime, self.origzone)

