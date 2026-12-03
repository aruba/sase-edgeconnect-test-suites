import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase6,
    pytest.mark.port_flexibility1_4,
    pytest.mark.TestPortFlexibilityDualBridgeWithSecondaryInterfaceLan012LanWan012Wan,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityDualBridgeWithSecondaryInterfaceLan012LanWan012Wan(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3720: WEBUI/CLI - Tri Bridge Secondary Interface LAN0, LAN1, LAN2 -LAN-if, WAN0, WAN1, WAN2 - WAN-if
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
    
    def init(self):
        self.target_mode = 'bridge'
        self.wanIPs = [[self.tb_para["SP10_APPIP"], self.tgs[1]['app_ip']],
                       [self.tb_para["SP11_APPIP"], self.tgs[1]['app_ip']],
                       [self.tb_para["SP15_APPIP"], self.tgs[1]['app_ip']],
                       ["0.0.0.0", self.tgs[1]['app_ip']],
                       ["0.0.0.0", self.tgs[1]['app_ip']],
                       ["0.0.0.0", self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG10_DPIP'], self.tgs[1]['datapath_ip']],
                        [self.tb_para['TG11_DPIP'], self.tgs[1]['datapath_ip']],
                        [self.tb_para['TG16_DPIP'], self.tgs[1]['datapath_ip']]]
        self.reboot_required = True
        self.flow_test_required = True

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def switchMode(self):
        interfaceNames = ["bvi0", "bvi1", "bvi2"]
        lanIfs = ["lan0", "lan1", "lan2"]
        wanIfs = ["wan0", "wan1", "wan2"]
        self.step.genStep("Verify Port list CLI command")
        self.reboot()
        self.changeVmNic(False)  # Switch to bridge mgmt label "VM Network"
        self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
        self.spsessions[0].close()
        time.sleep(100)
        self.spsessions[0] = ApplianceSession(self.sps[0])

        self.spsessions[0].execute("no system mode")
        ips = [self.wanIPs[0][0], self.wanIPs[1][0], self.wanIPs[2][0]]
        nhs = [re.findall(r'.*\.', ips[0])[0] + '1', re.findall(r'.*\.', ips[1])[0] + '1', re.findall(r'.*\.', ips[2])[0] + '1']
        for i in range(len(interfaceNames)):
            self.spsessions[0].execute("interface %s ip address %s /24 nexthop %s portlist %s,%s" % (interfaceNames[i], ips[i], nhs[i], lanIfs[i], wanIfs[i]))
            self.spsessions[0].execute("system mode bridge %s inbound-max-bw 0" % (interfaceNames[i]))
            self.spsessions[0].execute("system mode bridge %s outbound-max-bw 4000" % (interfaceNames[i]))

        self.step.genStep("Configure the secondary IP address.")
        ip1 = self.tgs[0]['app_ip']
        ip_sec1 = "%s%s" % (re.findall(r'.*\.', ip1)[0], int(re.findall(r'\d+$', ip1)[0]) + 1)
        self.wanIPs[3][0] = ip_sec1
        nh1 = re.findall(r'.*\.', ip1)[0] + '1'
        self.spsessions[0].execute("interface %s:1 ip address %s /24 nexthop %s" % (interfaceNames[0], ip_sec1, nh1))
        self.spsessions[0].execute("system mode bridge %s:1 outbound-max-bw 4000" % (interfaceNames[0]))

        ip2 = self.tb_para["SP11_APPIP"]
        ip_sec2 = "%s%s" % (re.findall(r'.*\.', ip2)[0], int(re.findall(r'\d+$', ip2)[0]) + 1)
        self.wanIPs[4][0] = ip_sec2
        nh2 = re.findall(r'.*\.', ip2)[0] + '1'
        self.spsessions[0].execute("interface %s:1 ip address %s /24 nexthop %s" % (interfaceNames[1], ip_sec2, nh2))
        self.spsessions[0].execute("system mode bridge %s:1 outbound-max-bw 4000" % (interfaceNames[1]))

        ip3 = self.tb_para["SP15_APPIP"]
        ip_sec3 = "%s%s" % (re.findall(r'.*\.', ip3)[0], int(re.findall(r'\d+$', ip3)[0]) + 1)
        self.wanIPs[5][0] = ip_sec3
        nh3 = re.findall(r'.*\.', ip3)[0] + '1'
        self.spsessions[0].execute("interface %s:1 ip address %s /24 nexthop %s" % (interfaceNames[2], ip_sec3, nh3))
        self.spsessions[0].execute("system mode bridge %s:1 outbound-max-bw 4000" % (interfaceNames[2]))

        self.spsessions[0].execute("write memory")

        self.step.genStep("Verify the routing table is not corrupted after a mode or interface is added")
        self.step.genStep("Verify the interfaces are displayed via the CLI.")

        response = self.spsessions[0].execute("show interfaces bvi0")
        assert_true(ip_sec1 in response)
        response = self.spsessions[0].execute("show interfaces bvi1")
        assert_true(ip_sec2 in response)
        response = self.spsessions[0].execute("show interfaces bvi2")
        assert_true(ip_sec3 in response)

        response = self.spsessions[0].execute("show ip route")
        assert_true(interfaceNames[0] in response)

        sys_info = getSystemInfo(self.spsessions[0])
        assert_true(ips[0] in sys_info['IP Address (bvi0)'])
        assert_true(ips[1] in sys_info['IP Address (bvi1)'])
        assert_true(ips[2] in sys_info['IP Address (bvi2)'])

    def configTgNetwork(self):
        self.step.genStep("Change network configuration on tga.")
        self.tgs_info[9]['tgsess'].execute("ifdown eth1:2")

    def test_PortFlexibilityDualBridgeWithSecondaryInterfaceLan012LanWan012Wan(self):
        self.systemVxoaPortFlexibilityTemp()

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
            # Restore vm configuration
            self.restoreVmNetwork()
            time.sleep(100)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
