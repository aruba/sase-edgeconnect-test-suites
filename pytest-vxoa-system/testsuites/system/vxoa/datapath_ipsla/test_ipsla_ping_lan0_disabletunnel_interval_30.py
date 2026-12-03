import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_mini_reg,
    pytest.mark.systemtest_vxoa_ipsla_ping,
    pytest.mark.test_ipsla_ping_lan0_disabletunnel_interval_30
]
class TestIpslaPingLan0DisableTunnelInterval30(SystemVxoaIPSLATemp,TestCase):
    """
    VXOA-28329: IP SLA - Ping monitor - set monitor type=ping; address =X.X.X.X; Interface= lan0 ; keep-alive/up threshold/down threshold/interval = 1/1/30/30 sec;down-action=disable tunnel & up-action=enable tunnel
    author: jli
    """

    def init(self):
        self.interval = self.drive_data['interval'][1]
        self.attributes_type = self.drive_data['attributes_type'][4]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['dn_action'][5]
        self.mgr_ip_monitor = self.drive_data['mgr_ip_monitor'][0]
        self.opr_ip_monitor = self.drive_data['opr_ip_monitor'][0]
        self.up_action = self.drive_data['up_action'][3]
        self.monitor_port = self.drive_data['monitor_port'][0]
        self.monitor_type = self.drive_data['monitor_type'][1]

    def before(self):
        self.createPassthroughTunnel()

    def after(self):
        self.deletePassthroughTunnel()

    """
    def checkDownResults(self):
        sess = self.spsessions[2]
        response = sess.execute("show tunnel test_aa summary")
        count = response.count("Down - IP SLA Disabled")
        count1 = response.count("Up - IP SLA Disabled")
        if count == 1 or count1 == 1:
            self.step.genInfo("IP SLA disable the tunnel.")
        else:
            assert_true(False, 'Disable tunnel failed.')

    def checkUpResults(self):
        sess = self.spsessions[2]
        response = sess.execute("show tunnel test_aa summary")
        count = response.count("Up - Active")
        if count == 1:
            self.step.genInfo("Tunnels resotre to up/active.")
        else:
            assert_true(False, 'Enable tunnel failed.')
    """

    def checkDownResults(self):
        sess = self.spsessions[2]
        flag = 0
        for iter in range(10):
            logging.info("Iteration #%s:" % (iter + 1))
            response = sess.execute("show tunnel test_aa summary")
            count = response.count("Down - IP SLA Disabled")
            count1 = response.count("Up - IP SLA Disabled")
            if count == 1 or count1 == 1:
                flag = 1
                break
        if flag:
            self.step.genInfo("IP SLA disable the tunnel.")
        else:
            assert_true(False, 'Disable tunnel failed.')

    def checkUpResults(self):
        sess = self.spsessions[2]
        flag = 0
        for iter in range(10):
            response = sess.execute("show tunnel test_aa summary")
            count = response.count("Up - Active")
            if count == 1:
                self.step.genInfo("Tunnels resotre to up/active.")
                flag = 1
                break
        if not flag:
            assert_true(False, 'Enable tunnel failed.')


    def test_IpslaPingLan0DisableTunnelIInterval30(self):
        self.systemVxoaIPSLATemp()
