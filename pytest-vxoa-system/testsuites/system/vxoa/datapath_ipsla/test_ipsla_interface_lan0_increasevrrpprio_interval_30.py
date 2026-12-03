import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_mini_reg,
    pytest.mark.systemtest_vxoa_ipsla_interface,
    pytest.mark.test_ipsla_interface_lan0_increasevrrpprio_interval_30
]
class TestIpslaInterfaceLan0IncreaseVrrpPrioInterval30(SystemVxoaIPSLATemp,TestCase):
    """
    VXOA-27979: set monitor type=interface;select-interface=lan0;interval=30 sec;down-action=increase vrrp prio & up-action=Vrrp default
    author: jli
    """

    def init(self):
        self.interval = self.drive_data['interval'][1]
        self.attributes_type = self.drive_data['attributes_type'][3]
        self.up_action = self.drive_data['up_action'][1]
        self.monitor_type = self.drive_data['monitor_type'][0]
        self.monitor_port = self.drive_data['monitor_port'][0]
        self.action_port = self.drive_data['action_port'][1]
        self.dn_action = self.drive_data['dn_action'][0]
        self.mgr_port_monitor = self.drive_data['mgr_port_monitor'][0]
        self.opr_port_monitor = self.drive_data['opr_port_monitor'][0]
        self.inc_prio = 20
        self.dec_prio = None
        self.default_prio = self.getVRRPstatus()

    def after(self):
        pass

    def checkDownResults(self):
        up_prio = self.getVRRPstatus()
        if int(up_prio) == int(self.default_prio) + self.inc_prio:
            self.step.genStep('The default prio is %s, then now the current prip is %s, the prio is inscreased to %s.'% (self.default_prio, up_prio, self.inc_prio))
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

    def test_IpslaInterfaceLan0IncreaseVrrpPrioInterval30(self):
        self.systemVxoaIPSLATemp()
