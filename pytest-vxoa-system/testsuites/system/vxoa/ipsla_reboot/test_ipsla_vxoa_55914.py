import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_misc,
    pytest.mark.test_ipsla_vxoa_55914
]
class TestIPSLAVXOA55914(SystemVxoaIPSLARebootTemp,TestCase):
    """
    This test covers automation for VXOA-55914, VXOA-55579
    VXOA-55914: IPSLA: HTTP ping monitor does not transition from INIT to Down
    VXOA-55579: IP SLA alarms are not cleared even when the corresponding IP SLA rules no longer exist.
    author: rbaranwal
    """

    def test_ipsla_vxoa_55914(self):
        self.overlaysSetupAndApply()
        self.ol_tunnel = self.getTunnelInfo(self.spsession)['name'].split('(')[0]
        self.addNewLabel()
        self.verifyAddedLables()
        self.addLoopbackInterface(label_index=self.source_interface_label_index)
        #VXOA-55914 IPSLA: HTTP ping monitor does not transition from INIT to Down
        # Steps: Shutdown wanem interface
        # Add IPSLA Rule
        # Check IPSLA state
        # Up interface
        # Check IPSLA state
        self.shutdownInterface()
        self.configureIPSLA(monitor_type='http-monitor', use_sourceport=False, use_srclabel=True)
        self.ipsla_state_expected="Down"
        self.checkIPSLAState()
        self.checkalarm(alarm_expected=True)
        self.upInterface()
        self.ipsla_state_expected = "Up"
        self.checkIPSLAState()
        self.checkalarm()
        self.deleteIPSLARule()
        self.configureIPSLA(monitor_type='http-monitor', use_sourceport=False, use_srclabel=True)
        self.ipsla_state_expected = "Up"
        self.checkIPSLAState()
        self.checkalarm()
        self.shutdownInterface()
        self.ipsla_state_expected = "Down"
        self.checkIPSLAState()
        self.checkalarm(alarm_expected=True)
        # VXOA-55579: IP SLA alarms are not cleared even when the corresponding IP SLA rules no longer exist.
        # Delete IPSLA rule and verify, existing alarm is gone.
        self.deleteIPSLARule()
        self.step.genInfo("Waiting for 10 secs")
        time.sleep(10)
        self.checkalarm()

    def tearDown(self):
        self.step.genStep('Restore all settings.')
        self.upInterface()
        self.remove_loopback(sps=[self.sp])
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.delNewLabel()






