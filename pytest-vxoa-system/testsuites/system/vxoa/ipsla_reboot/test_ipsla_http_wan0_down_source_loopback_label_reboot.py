import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_misc,
    pytest.mark.test_ipsla_http_wan0_down_source_loopback_label_reboot
]
class TestIpslaHttpWan0DownSourceLoopbackLabelReboot(SystemVxoaIPSLARebootTemp,TestCase):
    """
    This testcase is to automate reboot scenario for TE-747 for ping monitor,
    and automation steps for VXOA-39911, VXOA-50469, VXOA-57185.
    TE-747: Automation for IPSLA reboot test case
    VXOA-39911: labels not mapped to interfaces correctly - causing ipsla failures
    VXOA-50469: IP SLA change URL from incorrect to correct , but ipsla remains down
    VXOA-57185: Manually created IPSLA rules that use a label name always show "an IPSLA rule is not installed"

    author: rbaranwal
    """

    def test_ipsla_http_wan0_down_source_loopback_label_reboot(self):
        self.step.genInfo("Verifying VXOA-39911: labels not mapped to interfaces correctly - causing ipsla failures")
        self.addNewLabel()
        self.verifyAddedLables()
        self.addLoopbackInterface(label_index=self.source_interface_label_index)
        self.overlaysSetupAndApply()
        self.ol_tunnel = self.getTunnelInfo(self.spsession)['name'].split('(')[0]
        self.step.genInfo("Verifying VXOA-50469: IP SLA change URL from incorrect to correct , but ipsla remains down")
        self.ipsla_manager = self.http_ipsla_manager
        self.configIPSLAForHttp(use_srclabel=True, url='invalid-url.com')
        self.ipsla_state_expected = "Down"
        self.checkIPSLAState()
        self.checkalarm(alarm_expected=True)
        self.step.genInfo("Verifying VXOA-57185 Manually created IPSLA rules that use a label name always show an IPSLA rule is not installed")
        self.configureIPSLA(monitor_type='http-monitor', use_srclabel=True)
        self.ipsla_state_expected="Up"
        self.checkIPSLAState()
        self.checkalarm()
        self.step.genInfo("Verification completed for VXOA-57185")
        self.shutdownInterface()
        self.ipsla_state_expected = "Down"
        self.checkIPSLAState()
        self.checkalarm(alarm_expected=True)
        self.step.genInfo("Verification completed for VXOA-50469")
        self.upInterface()
        self.reboot()
        self.step.genInfo("Waiting for 120 secs.")
        time.sleep(120)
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