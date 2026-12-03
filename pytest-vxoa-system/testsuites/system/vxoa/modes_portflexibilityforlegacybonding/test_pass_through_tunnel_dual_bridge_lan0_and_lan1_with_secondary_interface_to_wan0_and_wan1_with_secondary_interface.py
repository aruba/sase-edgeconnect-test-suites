import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.port_flexibility2_1,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityPassThroughTunnelDualBridgeLan0Lan1WithSecondaryInterfaceToWan0Wan1WithSecondaryInterface(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-3879:Dual Bridge Mode - Lan0 and Lan1 (Lan-If) with sec int to Wan0 and WAN1 (WAN-If) with sec int
    author: xtu
    """

    def init_sps(self):
        self.spa = 'c'
        self.other = 'tgd' #auto-tgd, just for tunnel name

    def init(self):
        self.target_mode = 'bridge'
        self.tgs_info = createSpecificTgInfos(["tgc", "tge", "tgd"]) # This name is from Components section
        self.wanIPs = [[self.tb_para['SP3_APPIP'], self.tb_para['TG4_DPIP']], ["", self.tb_para['TG4_DPIP']]]
        self.tgdpIPs = [[self.tb_para['TG3_DPIP'], self.tb_para['TG4_DPIP']], [self.tb_para['TG5_DPIP'], self.tb_para['TG4_DPIP']]]

    def getOrigModeConfig(self):
        return ["no interface bvi0:1", "no interface bvi1:1"] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']

    def switchMode(self):
        ip1 = self.tb_para['SP3_APPIP']
        ip2 = self.tb_para['SP5_APPIP']
        self.sec_ip2 = "%s%s" % (re.findall(r'.*\.', ip2)[0], int(re.findall(r'\d+$', ip2)[0]) + 1)
        sec_nh2 = re.findall(r'.*\.', ip2)[0] + '1'
        self.wanIPs[1][0] = self.sec_ip2

        self.spsessions[0].execute("interface bvi1:1 ip address %s /24 nexthop %s" % (self.sec_ip2, sec_nh2))
        time.sleep(10)
        self.spsessions[0].execute("interface bvi1:1 inbound-max-bw 0")
        self.spsessions[0].execute("interface bvi1:1 outbound-max-bw 4000")
        self.spsessions[0].execute("write memory")

        sys_info = getSystemInfo(self.spsessions[0])
        assert_true(ip1 in sys_info['IP Address (bvi0)'])
        assert_true(ip2 in sys_info['IP Address (bvi1)'])

        response = self.spsessions[0].execute("show interfaces bvi1")
        assert_true(self.sec_ip2 in response)

    def configTgNetwork(self):
        self.step.genStep("On tgc2, add a new route entry to the subnet of appliance wan side.")
        response = self.tgs_info[1]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[1]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[1]['tgsess'].execute("ip route add default via %s" % self.sec_ip2)
        self.step.genInfo("Ip routes: %s." % self.tgs_info[1]['tgsess'].execute("ip route"))

    def restoreTgNetwork(self):
        response = self.tgs_info[1]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[1]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[1]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP5_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[1]['tgsess'].execute("ip route"))
    
    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("wr m")
        self.spsessions[0].execute("reboot noconfirm")
        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.spsessions[0].close()
        self.step.genInfo("Sleep 120 seconds.")
        time.sleep(120)
    
    def test_PortFlexibilityPassThroughTunnelDualBridgeLan0Lan1WithSecondaryInterfaceToWan0Wan1WithSecondaryInterface(self):
        self.systemVxoaPassThroughTunnelTemp()
