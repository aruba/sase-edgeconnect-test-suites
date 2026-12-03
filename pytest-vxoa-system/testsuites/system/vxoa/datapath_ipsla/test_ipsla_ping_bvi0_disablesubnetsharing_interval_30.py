import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_ping_bridge,
    pytest.mark.test_ipsla_ping_bvi0_disablesubnetsharing_interval_30
]
class TestIpslaPingBvi0DisableSubnetSharingInterval30(SystemVxoaIPSLABridgeTemp,TestCase):
    """
    VXOA-28686: IP SLA - Ping monitor - set monitor type=ping; address =X.X.X.X; Interface= bvi0 ; keep-alive/up threshold/down threshold/interval = 1/1/30/30 sec;down-action=disable tunnel & up-action=enable tunnel
    author: jli
    """

    def init(self):
        self.interval = self.drive_data['interval'][1]
        self.attributes_type = self.drive_data['attributes_type'][2]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['dn_action'][10]
        self.mgr_ip_monitor = self.drive_data['mgr_ip_monitor'][1]
        self.opr_ip_monitor = self.drive_data['opr_ip_monitor'][1]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_port = self.drive_data['monitor_port'][3]
        self.monitor_type = self.drive_data['monitor_type'][1]

    def checkDownResults(self):
        response = self.spsessions[1].execute("show subnet learned")
        metric = re.findall(r'(\d+.*?):',response)
        if metric:
            assert_true(False, '"disable subnet sharing" does not work.')
        else:
            self.step.genStep('"disable subnet sharing" works well.')

    def checkUpResults(self):
        response = self.spsessions[1].execute("show subnet learned")
        metric = re.findall(r'(\d+.*?):',response)
        for i in range(len(metric)):
            if metric[i]:
                self.step.genStep('%s subnet learned from peer' % metric[i])
            else:
                assert_true(False, '"disable subnet sharing" does not work.')

    def test_IpslaPingBvi0DisableSubnetSharingInterval30(self):
        self.systemVxoaIPSLABridgeTemp()
