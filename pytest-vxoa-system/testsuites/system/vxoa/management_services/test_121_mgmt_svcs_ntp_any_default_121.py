import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_mini_reg,
    pytest.mark.systemtest_vrf_mgmtsvcs_ntp,
    pytest.mark.test_121_mgmt_svcs_ntp_any_default_121
]
class TestMgmtSvcsNTPAnyDefault(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-60331: Testcase to Verify NTP with any interface in default VRF and not accessible through interfaces in other VRFs.
    features: management services
    author: rbaranwal
    """

    def test_121_mgmt_svcs_ntp_any_default_121(self):
        self.updateMGMTServices(self.sp1['name'], ntpd="any")
        self.process_ipaddr = '0.0.0.0'
        self.process_port = '123'

        resp = self.getNTPdetails(self.sp1)
        self.origNTP, self.origDatetime, self.origzone = str(resp[0]), str(resp[1]), str(resp[2])

        #assert_true(self.verifyNTPMgmtSvc(self.sp1, self.spb_lan0)) # red vrf
        self.step.genStep('1')
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.local_tg2_dpip, verify_flow=False))
        # Added the alarm check as part of TE-1221
        time.sleep(60)
        self.checkalarm(sp=self.sp1, name="ntpd_server_unreachable", expected_alarm=0)
        self.step.genStep('2')
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.wanem_datapath_ip, verify_flow=False))
        # Added the alarm check as part of TE-1221
        time.sleep(60)
        self.checkalarm(sp=self.sp1, name="ntpd_server_unreachable", expected_alarm=0)
        self.step.genStep('3')
        assert_false(self.verifyNTPMgmtSvc(self.sp1, self.remote_tg2_dpip, verify_flow=False))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], ntpd="any")
        self.configureNTP(self.sp1, self.origNTP, self.origDatetime, self.origzone)




