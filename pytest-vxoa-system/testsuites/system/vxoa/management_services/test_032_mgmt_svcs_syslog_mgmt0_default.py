import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_mini_reg,
    pytest.mark.systemtest_vrf_mgmtsvcs_syslog,
    pytest.mark.test_032_mgmt_svcs_syslog_mgmt0_default
]
class TestMgmtSvcsSyslogMgmt0Default(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-57595: Testcase to Verify Syslog with mgmt0 in default VRF.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]

    def test_032_mgmt_svcs_syslog_mgmt0_default(self):
        self.updateMGMTServices(self.sp1['name'], syslogd="mgmt0")
        self.process_ipaddr = self.sp1['mgmt_addr']
        self.process_port = '514'

        self.step.genStep('Verify with syslog collector as tg management ip')
        self.syslog_hostsess = self.tg_server['tgsess']
        self.syslog_ip = self.tg_server['mgmt_addr']
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip, verify_flow=False))

        self.step.genStep('Verify with syslog collector as tg-eth1 ip')
        self.syslog_hostsess = self.tg_server['tgsess']
        self.syslog_ip = self.local_tg2_dpip
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip))

        self.step.genStep('Verify with syslog collector as wanem ip')
        self.syslog_hostsess = createWanemCliSession()
        self.syslog_ip = self.wanem_datapath_ip
        self.tx_action = self.expected_tx_action[1]
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip))

        self.step.genStep('Verify with syslog collector as remote tg-eth1 ip')
        self.syslog_hostsess = self.tg_client['tgsess']
        self.syslog_ip = self.tg_client['mgmt_addr']
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip, verify_flow=False))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], syslogd="any")
        self.removeSyslog(self.sp1, self.syslog_ip)
