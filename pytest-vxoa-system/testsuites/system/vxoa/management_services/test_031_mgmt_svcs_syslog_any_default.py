import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_mini_reg,
    pytest.mark.systemtest_vrf_mgmtsvcs_syslog,
    pytest.mark.test_031_mgmt_svcs_syslog_any_default
]
class TestMgmtSvcsSyslogAnyDefault(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-57594: Testcase to Verify Syslog with any interface in default VRF.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]

    def test_031_mgmt_svcs_syslog_any_default(self):
        self.updateMGMTServices(self.sp1['name'], syslogd="any")
        self.process_ipaddr='0.0.0.0'
        self.process_port='514'
        self.step.genStep('Verify with syslog collector as tg management ip')
        self.syslog_hostsess = self.tg_server['tgsess']
        self.syslog_ip = self.tg_server['mgmt_addr']
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip, verify_flow=False))

        self.step.genStep('Verify with syslog collector as tg-eth1 ip')
        self.syslog_hostsess = self.tg_server['tgsess']
        self.syslog_ip = self.local_tg2_dpip
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip, verify_flow=False))

        self.step.genStep('Verify with syslog collector as wanem ip')
        self.syslog_hostsess = createWanemCliSession()
        self.syslog_ip = self.wanem_datapath_ip
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip, verify_flow=False))

        self.step.genStep('Verify with syslog collector as remote tg-eth1 ip')
        self.syslog_hostsess = self.tg_client['tgsess']
        self.syslog_ip = self.remote_tg2_dpip
        assert_false(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip, verify_flow=False))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], syslogd="any")
        self.removeSyslog(self.sp1, self.syslog_ip)