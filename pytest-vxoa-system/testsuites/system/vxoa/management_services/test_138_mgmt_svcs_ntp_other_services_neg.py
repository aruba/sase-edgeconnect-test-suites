import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_ntp,
    pytest.mark.test_138_mgmt_svcs_ntp_other_services_neg
]
class TestMgmtSvcsNTPOtherServicesNeg(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-60347: Testcase to Verify ntp with changing source interfaces for other services.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']


    def test_138_mgmt_svcs_ntp_other_services_neg(self):

        self.updateMGMTServices(self.sp1['name'], ntpd="any")
        self.process_ipaddr = '0.0.0.0'
        self.process_port = '123'
        resp = self.getNTPdetails(self.sp1)
        self.origNTP, self.origDatetime, self.origzone = str(resp[0]), str(resp[1]), str(resp[2])

        # Configure ntp on tgb management ip
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.tg_server['mgmt_addr'], verify_flow=False))

        # Configure ntp via lan0 interface, configure tgb-eth1 as ntp ip
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.local_tg2_dpip, verify_flow=False))

        # Configure ntp via wan0 interface, configure wanem-eth2 as ntp ip
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.wanem_datapath_ip, verify_flow=False))


        #Configure ntp via wan0 interface, configure tgd-eth1 as ntp ip
        assert_false(self.verifyNTPMgmtSvc(self.sp1, self.remote_tg2_dpip, verify_flow=False))


        self.updateMGMTServices(self.sp1['name'], syslogd="lan0", node="any",
                                netflowd="lan2", snmpd="wan0", sshd="any")

        # Configure ntp on tgb management ip
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.tg_server['mgmt_addr'], verify_flow=False))

        # Configure ntp via lan0 interface, configure tgb-eth1 as ntp ip
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.local_tg2_dpip, verify_flow=False))

        # Configure ntp via wan0 interface, configure wanem-eth2 as ntp ip
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.wanem_datapath_ip, verify_flow=False))

        # Configure ntp via wan0 interface, configure tgd-eth1 as ntp ip
        assert_false(self.verifyNTPMgmtSvc(self.sp1, self.remote_tg2_dpip, verify_flow=False))


    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], netflowd="any", node="any",
                                ntpd="any", snmpd="any", sshd="any", syslogd="any")
        self.configureNTP(self.sp1, self.origNTP, self.origDatetime, self.origzone)

