import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase6,
    pytest.mark.port_flexibility1_1,
    pytest.mark.TestPortFlexibilityBridgeWithVlanInterfaceLan0LanWan0Wan,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityBridgeWithVlanInterfaceLan0LanWan0Wan(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3701:WEBUI/CLI - Bridge with VLAN Interface LAN0 -LAN-if, WAN0- WAN-if
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb", "tgj", "tgk"])  # This name is from Components section
    
    def init(self):
        self.target_mode = 'bridge'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']], [self.tb_para['SP10_VLANIP'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG10_DPIP'], self.tgs[1]['datapath_ip']]]
        self.flow_test_required = True

    def getOrigModeConfig(self):
        return ["no interface lan0.%s create" % self.tb_para["SP10_VLANID"], "no interface wan0.%s create" % self.tb_para["SP10_VLANID"]] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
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
        self.step.genStep("Configure the VLAN IP address.")
        self.reboot()
        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.spsessions[0].close()
        time.sleep(50)
        self.spsessions[0] = ApplianceSession(self.sps[0])
        time.sleep(30)
        self.spsessions[0].execute("interface %s.%s ip address %s /24 nexthop %s1" % (interfaceNames[0], self.tb_para["SP10_VLANID"], self.tb_para['SP10_VLANIP'], re.findall(r'.*\.', self.tb_para['SP10_VLANIP'])[0]))

        self.spsessions[0].execute("write memory")
        response = self.spsessions[0].execute("show interfaces bvi0")
        assert_true(ips[0] in response)

        response = self.spsessions[0].execute("show interfaces %s.%s"  % (interfaceNames[0], self.tb_para["SP10_VLANID"]))
        assert_true(self.tb_para['SP10_VLANIP'] in response)

        self.step.genStep("Verify the routing table is not corrupted after a mode or interface is added")
        self.step.genStep("Verify the interfaces are displayed via the CLI.")

        # response = self.spsessions[0].execute("show ip route")
        # for i in range(len(interfaceNames)):
        #     assert_true(interfaceNames[i] in response)

        self.reboot_required = False

    def test_PortFlexibilityBridgeWithVlanInterfaceLan0LanWan0Wan(self):
        self.systemVxoaPortFlexibilityTemp()

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
            if self.flow_test_required:
                list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
                resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            time.sleep(15)
            self.reboot()
            list(map(lambda x: x.close(), self.spsessions))
            time.sleep(60)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
