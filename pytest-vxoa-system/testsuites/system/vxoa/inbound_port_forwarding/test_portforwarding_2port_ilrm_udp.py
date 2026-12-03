import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding,
    pytest.mark.test_PortForwarding2PortILRMUDP,
    pytest.mark.skip()
]
class TestPortForwarding2PortILRMUDP(SystemInboundPortForwardingTemp, TestCase):
    """
    VXOA-39697: Inbound Port Forwarding: 2 Port Inline Router Mode: UDP Traffic
    author: ytan
    """
    def before(self):
        self.tb_para['TG2_DPIP'] = (lab_credentials.get('ip_0870'))
        self.sys_mode = getSystemMode(self.spsessions[2])
        self.skip_errors = True
        self.step.genStep("0. Change spb to inline mode before testing")
        self.changeApplianceTo(spsession=self.spsessions[2], tgsession=self.tgs[0]['tgsess'], dest_mode="inline")
        session.waitForAppliancesToReboot([self.spsessions[2]])
        self.step.genStep("Wait 30 seconds to reboot %s" % self.sp_names[2])
        time.sleep(50)
        self.step.genStep("Regain appliance session")
        self.spsessions[2].close()
        self.spsessions[2] = ApplianceSession(self.sps[2])

        self.sys_mode = getSystemMode(self.spsessions[2])
        assert_true(self.sys_mode == 'router-inline', 'Switch to inline route failed')

        self.spsessions[2].execute("no cli session paging enable")
        cmds = [x for x in self.spsessions[2].execute('show running-config').splitlines() if 'system router' in x and ("lan1" in x or "wan1" in x)]
        for i in range(len(cmds)):
            self.spsessions[2].execute('no %s' % ' '.join(cmds[i].split()[:3]))

        self.configureTG()
        self.step.genInfo("Configure tg network done.")

    def test_PortForwarding2PortILRMUDP(self):
        self.systemInboundPortForwardingTemp()



