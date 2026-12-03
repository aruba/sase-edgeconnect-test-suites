import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_syslog,
    pytest.mark.test_048_mgmt_svcs_syslog_other_services_neg
]
class TestMgmtSvcsSyslogOtherServicesNeg(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-57610: Testcase to Verify Syslog is not affected by changing the src interface of other management services.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']

    def test_048_mgmt_svcs_syslog_other_services_neg(self):
        self.updateMGMTServices(self.sp1['name'], syslogd="any")
        self.process_ipaddr = '0.0.0.0'
        self.process_port = '514'

        self.step.genStep('Verify with syslog collector as tg management ip')
        self.syslog_hostsess = self.tg_server['tgsess']
        self.syslog_ip = self.tg_server['mgmt_addr']
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip, verify_flow=False))

        self.step.genStep('Verify with syslog collector as tg-eth1')
        self.syslog_hostsess = self.tg_server['tgsess']
        self.syslog_ip = self.local_tg2_dpip
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip, verify_flow=False))

        self.step.genStep('Verify with syslog collector as wanem ip')
        self.syslog_hostsess = createWanemCliSession()
        self.syslog_ip = self.wanem_datapath_ip
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip, verify_flow=False))

        self.step.genStep('Verify with syslog collector as remot tg-eth1 ip')
        self.syslog_hostsess = self.tg_client['tgsess']
        self.syslog_ip = self.remote_tg2_dpip
        assert_false(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip, verify_flow=False))

        self.updateMGMTServices(self.sp1['name'], netflowd="lan0", node="any",
                                ntpd="lan2", snmpd="wan0", sshd="any")

        self.step.genStep('Verify with syslog collector as tg management ip again')
        self.syslog_hostsess = self.tg_server['tgsess']
        self.syslog_ip = self.tg_server['mgmt_addr']
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip, verify_flow=False))

        self.step.genStep('Verify with syslog collector as tg-eth1 again')
        self.syslog_hostsess = self.tg_server['tgsess']
        self.syslog_ip = self.local_tg2_dpip
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip, verify_flow=False))

        self.step.genStep('Verify with syslog collector as wanem again')
        self.syslog_hostsess = createWanemCliSession()
        self.syslog_ip = self.wanem_datapath_ip
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip, verify_flow=False))

        self.step.genStep('Verify with syslog collector as remote tg-eth1 again')
        self.syslog_hostsess = self.tg_client['tgsess']
        self.syslog_ip = self.remote_tg2_dpip
        assert_false(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip, verify_flow=False))


    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], netflowd="any", node="any",
                                ntpd="any", snmpd="any", sshd="any", syslogd="any")
        self.removeSyslog(self.sp1, self.syslog_ip)