import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase6,
    pytest.mark.port_flexibility1_2,
    pytest.mark.TestPortFlexibilityBridgeWithSecondaryInterfaceLan0LanWan0Wan,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityBridgeWithSecondaryInterfaceLan0LanWan0Wan(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3697:WEBUI/CLI - Bridge with Secondary Interface - LAN0 -LAN-if, WAN0-WAN-if
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb", "tgj", "tgk"])  # This name is from Components section
    
    def init(self):
        self.target_mode = 'bridge'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']], ["0.0.0.0", self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG10_DPIP'], self.tgs[1]['datapath_ip']]]
        self.flow_test_required = True

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def switchMode(self):
        interfaceNames = ["bvi0"]
        lanIfs = ["lan0"]
        wanIfs = ["wan0"]
        self.step.genStep("Verify Port list CLI command")
        self.spsessions[0].execute("no system mode")
        ips = [self.wanIPs[0][0]]
        nhs = [re.findall(r'.*\.', ips[0])[0] + '1']
        for i in range(len(interfaceNames)):
            self.spsessions[0].execute("interface %s ip address %s /24 nexthop %s portlist %s,%s" % (interfaceNames[i], ips[i], nhs[i], lanIfs[i], wanIfs[i]))
            self.spsessions[0].execute("system mode bridge %s inbound-max-bw 0" % (interfaceNames[i]))
            self.spsessions[0].execute("system mode bridge %s outbound-max-bw 4000" % (interfaceNames[i]))

        self.spsessions[0].execute("write memory")
        self.reboot()
        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.spsessions[0].close()
        time.sleep(30)
        self.spsessions[0] = ApplianceSession(self.sps[0])

        self.step.genStep("Configure the secondary IP address.")
        ip = self.tgs[0]['app_ip']
        ip_sec = "%s%s" % (re.findall(r'.*\.', ip)[0], int(re.findall(r'\d+$', ip)[0]) + 1)
        self.wanIPs[1][0] = ip_sec
        nh = re.findall(r'.*\.', ip)[0] + '1'
        self.spsessions[0].execute("interface %s:1 ip address %s /24 nexthop %s" % (interfaceNames[0], ip_sec, nh))

        self.spsessions[0].execute("write memory")
        response = self.spsessions[0].execute("show interfaces bvi0")
        assert_true(ip_sec in response)

        self.step.genStep("Verify the routing table is not corrupted after a mode or interface is added")
        self.step.genStep("Verify the interfaces are displayed via the CLI.")

        response = self.spsessions[0].execute("show ip route")
        for i in range(len(interfaceNames)):
            assert_true(interfaceNames[i] in response)

        nexthop = re.findall(r'.*\.', self.tb_para["SP1_APPIP"])[0] + '1'
        self.spsessions[0].execute("subnet %s0/24 nexthop %s" % (re.findall(r'.*\.', self.tgs_info[1]['datapath_ip'])[0], nexthop))
        self.reboot_required = False

    def test_PortFlexibilityBridgeWithSecondaryInterfaceLan0LanWan0Wan(self):
        self.systemVxoaPortFlexibilityTemp()

    def configTgNetwork(self):
        self.tgs_info[2]['tgsess'].execute("ifdown eth1; sleep 5; ifup eth1")
        time.sleep(20)
        self.tgs_info[2]['tgsess'].execute("ifdown eth1:1; ifdown eth1:2")

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            # Abort traffic and restore network configuration on TG
            if self.flow_test_required:
                abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
                pingAbort(self.tgs[0])
            self.restoreTgNetwork()
            clearAllTgInfos(self.tgs_info)

            # Restore route policy, tunnel, system mode
            if self.flow_test_required:
                list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
                resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
            time.sleep(15)
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            self.reboot()
            list(map(lambda x: x.close(), self.spsessions))
            time.sleep(90)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
