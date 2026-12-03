import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_mini_reg,
    pytest.mark.systemtest_vxoa_ipsla_vrrp,
    pytest.mark.test_ipsla_vrrp_data_disablesubnetsharing_interval_30
]
class TestIpslaVRRPDataDisableSubnetSharingInterval30(SystemVxoaIPSLATemp,TestCase):
    """
    VXOA-28636: IP SLA - VRRP monitor - set monitor type=vrrp-mon ; interface =data ; interval =30 sec;down-action=disable subnet sharing & up-action=default subnet action
    author: jli
    """

    def init(self):
        self.interval = self.drive_data['interval'][1]
        self.attributes_type = self.drive_data['attributes_type'][2]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_type = self.drive_data['monitor_type'][2]
        self.monitor_label = 'DATA'
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['dn_action'][3]
        self.mgr_vrrp_monitor = self.drive_data['mgr_vrrp_monitor'][0]
        self.opr_vrrp_monitor = self.drive_data['opr_vrrp_monitor'][0]

    def checkDownResults(self):
        response = self.spsessions[3].execute("show subnet learned")
        metric = self.getMetrics(response)
        if len(metric) > 0:
            assert_true(False, '"disable subnet sharing" does not work.')
        else:
            self.step.genStep('"disable subnet sharing" works well.')

    def checkUpResults(self):
        response = self.spsessions[3].execute("show subnet learned")
        metric = self.getMetrics(response)
        assert_true(len(metric) > 0, "There is no metric in learned table")
        for i in range(len(metric)):
            if metric[i]:
                self.step.genStep('%s subnet learned from peer' % metric[i])
            else:
                assert_true(False, '"disable subnet sharing" does not work.')

    def test_IpslaVRRPDataDisableSubnetSharingInterval30(self):
        self.systemVxoaIPSLATemp()
