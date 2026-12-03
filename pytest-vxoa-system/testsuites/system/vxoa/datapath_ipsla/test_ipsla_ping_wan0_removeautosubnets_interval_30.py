import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_mini_reg,
    pytest.mark.systemtest_vxoa_ipsla_ping,
    pytest.mark.test_ipsla_ping_wan0_removeautosubnets_interval_30
]
class TestIpslaPingWan0RemoveautosubnetsInterval30(SystemVxoaIPSLATemp,TestCase):
    """
    VXOA-28347: IP SLA - Ping monitor - set monitor type=ping ; a ddress =X.X.X.X; Interface=wan0 ; keep-alive/up threshold/down threshold/interval = 1/1/30/30 sec;down-action=remove auto subnets & up-action=default subnet action
    author: jli
    """

    def init(self):
        self.interval = self.drive_data['interval'][1]
        self.attributes_type = self.drive_data['attributes_type'][0]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['dn_action'][6]
        self.mgr_ip_monitor = self.drive_data['mgr_ip_monitor'][2]
        self.opr_ip_monitor = self.drive_data['opr_ip_monitor'][2]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_port = self.drive_data['monitor_port'][1]
        self.monitor_type = self.drive_data['monitor_type'][1]

    def checkDownResults(self):
        response = self.spsessions[2].execute("show subnet")
        lines = response.splitlines()
        lines_count = len(lines)
        spa_prefix_len = self.spb_wan0_ip[:-2] + '0/24'
        for i in range(lines_count):
            if spa_prefix_len in lines[i].strip():
                self.step.genStep("IP SLA rule doesn't work")
            else:
                self.step.genStep("The specified IP %s has been deleted from subnet list" % spa_prefix_len)
                break

    def checkUpResults(self):
        response = self.spsessions[2].execute("show subnet")
        lines = response.splitlines()
        lines_count = len(lines)
        spa_prefix_len = self.spb_wan0_ip[:-2] + '0/24'
        for i in range(lines_count):
            if spa_prefix_len in lines[i].strip():
                self.step.genStep("The specified IP %s has been restored to subnet list" % spa_prefix_len)
                return
        assert_true(False, "Restore subnet failed")

    def test_IpslaPingWan0RemoveautosubnetsInterval30(self):
        self.systemVxoaIPSLATemp()
