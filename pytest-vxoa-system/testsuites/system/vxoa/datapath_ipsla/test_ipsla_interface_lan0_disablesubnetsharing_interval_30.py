import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_interface,
    pytest.mark.test_ipsla_interface_lan0_disablesubnetsharing_interval_30
]
class TestIpslaInterfaceLan0DisableSubnetSharingInterval30(SystemVxoaIPSLATemp,TestCase):
    """
    VXOA-27973: IP SLA - Interface monitor - set monitor type=interface;select-interface=lan0;interval=30 sec;down-action=disable subnet sharing & up-action=default subnet action
    author: jli
    """

    def init(self):
        self.interval = self.drive_data['interval'][1]
        self.attributes_type = self.drive_data['attributes_type'][2]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_type = self.drive_data['monitor_type'][0]
        self.monitor_port = self.drive_data['monitor_port'][0]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['dn_action'][0]
        self.mgr_port_monitor = self.drive_data['mgr_port_monitor'][0]
        self.opr_port_monitor = self.drive_data['opr_port_monitor'][0]

    def checkDownResults(self):
        response = self.spsessions[3].execute("show subnet learned")
        metric = re.findall(r'(\d+.*?):',response)
        if metric:
            assert_true(False, '"disable subnet sharing" does not work.')
        else:
            self.step.genStep('"disable subnet sharing" works well.')

    def checkUpResults(self):
        response = self.spsessions[3].execute("show subnet learned")
        metric = re.findall(r'(\d+.*?):',response)
        for i in range(len(metric)):
            if metric[i]:
                self.step.genStep('%s subnet learned from peer' % metric[i])
            else:
                assert_true(False, '"disable subnet sharing" does not work.')

    def test_IpslaInterfaceLan0DisableSubnetSharingInterval30(self):
        self.systemVxoaIPSLATemp()
