import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding,
    pytest.mark.test_PortForwarding2PortBridgeUDP,
    pytest.mark.skip()
]
class TestPortForwarding2PortBridgeUDP(SystemInboundPortForwardingTemp, TestCase):
    """
    VXOA-39944: Inbound Port Forwarding: 2 Port Bridge Mode with UDP Traffic
    author: ytan
    IMP: Toggling between Bridge to Inline mode causes much instability.
    So to prioritize ILRM Testing Disabling all Bridge Mode Testcases in Inbound Port Forwording.
    """
    def before(self):
        self.tb_para['TG2_DPIP'] = (lab_credentials.get('ip_0868'))
        self.sys_mode = getSystemMode(self.spsessions[2])
        self.step.genInfo("ECVB system mode %s" % self.sys_mode)
        self.skip_errors = True
        self.step.genStep("0. Change spb to bridge mode before testing")
        self.changeApplianceTo(spsession=self.spsessions[2], tgsession=self.tgs[0]['tgsess'], dest_mode="bridge")
        session.waitForAppliancesToReboot([self.spsessions[2]])
        self.step.genStep("Wait 30 seconds to reboot %s" % self.sp_names[2])
        time.sleep(90)
        self.step.genStep("Regain appliance session")
        self.spsessions[2].close()
        self.spsessions[2] = ApplianceSession(self.sps[2])

        self.sys_mode = getSystemMode(self.spsessions[2])
        assert_true(self.sys_mode == 'bridge', 'Switch to bridge failed')

        self.spsessions[2].execute('no interface bvi1')
        self.spsessions[2].execute('wr m')

        self.configureTG()
        self.step.genInfo("Configure tg network done.")
        self.configureNAT()

    def test_PortForwarding2PortBridgeUDP(self):
        self.systemInboundPortForwardingTemp()



