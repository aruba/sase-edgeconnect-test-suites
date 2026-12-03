import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_mini_reg,
    pytest.mark.systemtest_vxoa_ipsla_vrrp,
    pytest.mark.test_ipsla_vrrp_lan0_decreasevrrpprio_interval_1
]
class TestIpslaVRRPLan0DecreaseVrrpPrioInterval1(SystemVxoaIPSLATemp,TestCase):
    """
    VXOA-28458: IP SLA - VRRP monitor - set monitor type=vrrp-mon ; interface =lan0 ; interval =1 sec;down-action=decrease vrrp prio & up-action=Vrrp default
    author: jli
    """

    def init(self):
        self.interval = self.drive_data['interval'][0]
        self.attributes_type = self.drive_data['attributes_type'][3]
        self.up_action = self.drive_data['up_action'][1]
        self.monitor_type = self.drive_data['monitor_type'][2]
        self.monitor_port = self.drive_data['monitor_port'][0]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['dn_action'][4]
        self.mgr_vrrp_monitor = self.drive_data['mgr_vrrp_monitor'][0]
        self.opr_vrrp_monitor = self.drive_data['opr_vrrp_monitor'][0]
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

    def test_IpslaVRRPLan0DecreaseVrrpPrioInterval1(self):
        self.systemVxoaIPSLATemp()
