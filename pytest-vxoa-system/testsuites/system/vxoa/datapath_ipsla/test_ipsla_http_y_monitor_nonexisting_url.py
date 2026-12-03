import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla_http_mini,
    pytest.mark.test_ipsla_http_y_monitor_nonexisting_url
]
class TestIpslaHTTPMonitorNonExistingURL(SystemVxoaIPSLAHTTPTemp, TestCase):
    """
    VXOA-62133:
    To imrove code coverage.
    Testplan/Testcase numbers: Code_Coverage.xlsx/word_testplan/5
    Configure IPSLA with an non-exist domain address
    and verify error message in var/log/messages.
    author: Daneswari
    """

    def init(self):
        """
        ip-tracking action DN_ACTION_subnet-adv_4 attributes type=subnet-adv;port-name=lan0
        ip-tracking manager MGR_http-monitor_2 attributes operation=OPR_http-monitor_3;up-action=def-subnet;dn-action=DN_ACTION_subnet-adv_4;interval=30
        ip-tracking operation OPR_http-monitor_3 attributes type=http-monitor;http-monitor-url=www.google.com;http-timeout=5;ka=30;up-thresh=2;dn-thresh=1;port-name=lan0
        """
        self.attributes_type = self.drive_data['attributes_type'][6]
        self.action_port = self.drive_data['action_port'][0]
        self.dn_action = self.drive_data['down_action_http'][0]
        self.mgr_http_monitor = self.drive_data['mgr_http_monitor'][0]
        self.opr_http_monitor = self.drive_data['opr_http_monitor'][0]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_port = self.drive_data['monitor_port'][0]
        self.monitor_type = self.drive_data['monitor_type'][3]
        self.pt_name = "pt_test"
        self.sess = self.spsessions[0]
        self.url = "www.abbcdefgh.com"


    def test_ipsla_http_y_monitor_nonexisting_url(self):
        self.removeAllIPSLA()
        self.configHTTPIPSLA()
        applianceCliToShell(self.sess)
        time.sleep(60)
        log_res = self.sess.execute('grep -r "could not resolve url %s" /var/log/messages'%(self.url))
        applianceShellToCli(self.sess)
        ipsla_status = self.sess.execute('show ip-tracking ipsla-http-debug')
        assert_true("could not resolve url " in log_res)
        # assert_true("Resolved                                : FALSE" in ipsla_status)
        pattern = "Resolved.*: FALSE"
        assert_true(re.findall(pattern, ipsla_status))

    def tearDown_Case(self):
        self.removeAllIPSLA()

