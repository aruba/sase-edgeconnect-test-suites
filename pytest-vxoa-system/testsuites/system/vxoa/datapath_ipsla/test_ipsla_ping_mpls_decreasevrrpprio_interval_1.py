import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_mini_reg,
    pytest.mark.systemtest_vxoa_ipsla_ping,
    pytest.mark.test_ipsla_ping_mpls_decreasevrrpprio_interval_1
]
class TestIpslaPingMPLSDecreaseVrrpPrioInterval1(SystemVxoaIPSLATemp,TestCase):
    """
    VXOA-28404: IP SLA - Ping monitor - set monitor type=ping;n address =X.X.X.X; Iterface= mpls ; keep-alive/up threshold/down threshold/interval = 1/1/30/1 sec;down-action=disable tunnel & up-action=enable tunnel
    author: jli
    """

    def init(self):
        self.interval = self.drive_data['interval'][0]
        self.attributes_type = self.drive_data['attributes_type'][3]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['dn_action'][4]
        self.mgr_ip_monitor = self.drive_data['mgr_ip_monitor'][0]
        self.opr_ip_monitor = self.drive_data['opr_ip_monitor'][0]
        self.up_action = self.drive_data['up_action'][1]
        self.monitor_label = 'MPLS'
        self.monitor_type = self.drive_data['monitor_type'][1]
        self.dec_prio = 20
        self.default_prio = self.getVRRPstatus()

    def after(self):
        pass

    def checkDownResults(self):
        up_prio = self.getVRRPstatus()
        if int(up_prio) == int(self.default_prio) - self.dec_prio:
            self.step.genStep('The default prio is %s, then now the current prip is %s, the prio is descreased to %s.'% (self.default_prio, up_prio, self.dec_prio))
            self.step.genStep('Decrease vrrp prio works well.')
        else:
            assert_true(False, "Decrease vrrp prio works failed.")

    def checkUpResults(self):
        down_prio = self.getVRRPstatus()
        if down_prio == self.default_prio:
            self.step.genStep('The default prio is %s, then now the current prio is %s, they are same.' % (self.default_prio, down_prio))
            self.step.genStep('VRRT prio restore.')
        else:
            assert_true(False, "VRRT prio restore failed.")

    def test_IpslaPingMPLSDecreaseVrrpPrioInterval1(self):
        self.systemVxoaIPSLATemp()
