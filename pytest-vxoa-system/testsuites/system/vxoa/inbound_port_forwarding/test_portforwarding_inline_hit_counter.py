import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import time

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding,
    pytest.mark.test_portforwarding_inline_hit_counter
]
class TestPortForwarding2PortILRMUDP(SystemInboundPortForwardingTemp, TestCase):
    """
    VXOA-50504: Automation task for VXOA-49669 - Inbound Port forwarding Hit counter Reset Bug cli
    author: ytan
    """
    def init(self):
        self.tb_para['TG2_DPIP'] = (lab_credentials.get('ip_0882'))
        self.sys_mode = getSystemMode(self.spsessions[2])
        if "inline" in self.sys_mode:
            pass
        else:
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
        self.wanemsession1 = createWanemCliSession(1)

    def test_portforwarding_inline_hit_counter(self):

        self.step.genStep("1. Configure inline router mode with stateful firewall on spb")
        self.spsessions[2].execute("interface wan1 security-mode 2")
        self.spsessions[2].execute("no cli session paging enable")
        cmds = [x for x in self.spsessions[2].execute('show running-config').splitlines() if 'system router rtr4' in x and "security-mode" in x]
        for i in range(len(cmds)):
            self.spsessions[2].execute('%s 2' % ' '.join(cmds[i].split()[:6]))

        self.spsessions[2].execute(('system dnat-rules add ' + lab_credentials.get('ip_0877') + '/32,' + lab_credentials.get('ip_0878') + '/32,0-65535,any,' + lab_credentials.get('ip_0882') + ',0-65535,false,'))
        self.spsessions[2].execute('show system dnat-rules')

        self.step.genStep("Check hit counter is increasing by packet num")
        num1 = self.getCounter()
        self.sendTraffic(num=10)
        time.sleep(3)
        num2 = self.getCounter()
        if self.beyond940:
            assert_equal(num2 - num1, 1)
        else:
            assert_equal(num2 - num1, 10)
        self.sendTraffic(num=15)
        time.sleep(3)
        num3 = self.getCounter()
        if self.beyond940:
            assert_equal(num3, num2 + 1)
        else:
            assert_equal(num3, num2 + 15)

    def sendTraffic(self, num = 10):
        self.step.genInfo("Send %d packet" % num)
        self.wanemsession1.execute(("ping " + lab_credentials.get('ip_0878') + " -c %d") % num)

    def getCounter(self):
        output = self.spsessions[2].execute("tunbug -t 7 t 1")
        lines = output.splitlines()
        counter = 0
        for line in lines:
            fields = line.split(":")
            if fields[0].strip() == "rule 1":
                counter = int(fields[1])
                break
        self.step.genInfo("Counter value: %d" % counter)
        return counter

    def tearDown_Case(self):
        self.spsessions[2].execute("system dnat-rules delete")
        self.spsessions[2].execute("interface wan1 security-mode 0")
        cmds = [x for x in self.spsessions[2].execute('show running-config').splitlines() if 'system router rtr4' in x and "security-mode" in x]
        for i in range(len(cmds)):
            self.spsessions[2].execute('%s 0' % ' '.join(cmds[i].split()[:6]))





