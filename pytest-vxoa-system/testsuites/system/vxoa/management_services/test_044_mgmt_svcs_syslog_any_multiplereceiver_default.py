import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_syslog,
    pytest.mark.test_044_mgmt_svcs_syslog_any_multiplereceiver_default
]
class TestMgmtSvcsSyslogAnyDefault(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-57606: Testcase to Verify Syslog with multiple log receivers using interfaces and labels in default and non-default VRFs.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']

    def test_044_mgmt_svcs_syslog_any_multiplereceiver_default(self):
        self.updateMGMTServices(self.sp1['name'], syslogd=self.dep_interfaces[2])
        self.process_ipaddr = self.spb_lan1
        self.process_port = '514'

        self.restartSyslog(self.tg_server['tgsess'])
        self.restartSyslog(self.tg_client['tgsess'])
        self.step.genStep('Verify with 2 syslog collectors')
        self.configureMultipleSyslog(self.sp1, [self.local_tg2_dpip, self.remote_tg2_dpip])
        messages = self.tg_server['tgsess'].execute('cat /var/log/messages')
        result1 = re.findall('Added new remote logging host', messages)
        assert_true(result1)
        messages = self.tg_client['tgsess'].execute('cat /var/log/messages')
        result2 = re.findall('Added new remote logging host', messages)
        assert_true(result2)

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], syslogd="any")
        self.removeSyslog(self.sp1, self.local_tg2_dpip)
        self.removeSyslog(self.sp1, self.remote_tg2_dpip)