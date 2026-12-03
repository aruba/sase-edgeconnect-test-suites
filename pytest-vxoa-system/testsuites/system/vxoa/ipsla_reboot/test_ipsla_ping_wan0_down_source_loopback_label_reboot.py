import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_misc,
    pytest.mark.test_ipsla_ping_wan0_down_source_loopback_label_reboot
]
class TestIpslaPingWan0DownSourceLoopbackLabelReboot(SystemVxoaIPSLARebootTemp,TestCase):
    """
    This test covers automation for TE-747 for ping monitor.
    TE-747: Automation for IPSLA reboot test case
    author: rbaranwal
    """

    def test_ipsla_ping_wan0_down_source_loopback_label_reboot(self):
        self.addNewLabel()
        self.verifyAddedLables()
        self.addLoopbackInterface(label_index=self.source_interface_label_index)
        self.overlaysSetupAndApply()
        self.ol_tunnel = self.getTunnelInfo(self.spsession)['name'].split('(')[0]
        self.configureIPSLA(monitor_type='ip-monitor', use_srclabel=True)
        self.ipsla_state_expected = "Up"
        self.checkIPSLAState()
        self.checkalarm()
        self.shutdownInterface()
        self.ipsla_state_expected = "Down"
        self.checkIPSLAState()
        self.checkalarm(alarm_expected=True)
        self.upInterface()
        self.reboot()
        self.ipsla_state_expected = "Up"
        self.checkIPSLAState()
        self.checkalarm(alarm_expected=False)
        self.shutdownInterface()
        self.ipsla_state_expected = "Down"
        self.checkIPSLAState()
        self.checkalarm(alarm_expected=True)

    def tearDown(self):
        self.step.genStep('Restore all settings.')
        self.upInterface()
        self.deleteIPSLARule()
        self.remove_loopback(sps=[self.sp])
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.delNewLabel()