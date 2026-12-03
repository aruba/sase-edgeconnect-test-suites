import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.port_flexibility2_1,
    pytest.mark.TestPortFlexibilityPassThroughTunnelDualBridgeLan0Lan1WithVlanInterfaceToWan1Wan0WithVlanInterface,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityPassThroughTunnelDualBridgeLan0Lan1WithVlanInterfaceToWan1Wan0WithVlanInterface(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-3954:Dual Bridge Mode - Lan0 and Lan1 (Lan-If) with VLAN int to Wan1 and Wan0 (Wan-If) with VLAN int
    author: xtu
    """

    def init_sps(self):
        self.spa = 'c'
        self.other = 'tgd' #auto-tgd, just for tunnel name

    def init(self):
        self.target_mode = 'bridge'
        self.tgs_info = createSpecificTgInfos(["tgc", "tge", "tgd"]) # This name is from Components section
        self.tgs_info[1]['datapath_ip'] = self.tb_para['TG8_VLANIP']
        self.wanIPs = [[self.tb_para['SP5_APPIP'], self.tb_para['TG4_DPIP']], [self.tb_para['SP3_VLANIP'], self.tb_para['TG4_DPIP']]]
        self.tgdpIPs = [[self.tb_para['TG3_DPIP'], self.tb_para['TG4_DPIP']], [self.tb_para['TG8_VLANIP'], self.tb_para['TG4_DPIP']]]

    def getOrigModeConfig(self):
        return ["no interface bvi0.%s" % self.tb_para['SP3_VLANID'], "no interface bvi1.%s" % self.tb_para['SP5_VLANID']] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']

    def switchMode(self):
        ip1 = self.tb_para['SP3_APPIP']
        vid1 = self.tb_para['SP3_VLANID']
        vip1 = self.tb_para['SP3_VLANIP']
        vnh1 = re.findall(r'.*\.', vip1)[0] + '1'
        ip2 = self.tb_para['SP5_APPIP']
        vid2 = self.tb_para['SP5_VLANID']
        self.vip2 = self.tb_para['SP5_VLANIP']
        vnh2 = re.findall(r'.*\.', self.vip2)[0] + '1'

        self.spsessions[0].execute("interface bvi0.%s ip address %s /24 nexthop %s" % (vid1, vip1, vnh1))
        time.sleep(10)
        self.spsessions[0].execute("interface bvi0.%s inbound-max-bw 0" % vid1)
        self.spsessions[0].execute("interface bvi0.%s outbound-max-bw 4000" % vid1)
        self.spsessions[0].execute("interface bvi1.%s ip address %s /24 nexthop %s" % (vid2, self.vip2, vnh2))
        time.sleep(10)
        self.spsessions[0].execute("interface bvi1.%s inbound-max-bw 0" % vid2)
        self.spsessions[0].execute("interface bvi1.%s outbound-max-bw 4000" % vid2)
        self.spsessions[0].execute("write memory")

        sys_info = getSystemInfo(self.spsessions[0])
        assert_true(ip1 in sys_info['IP Address (bvi0)'])
        assert_true(ip2 in sys_info['IP Address (bvi1)'])

        response = self.spsessions[0].execute("show interfaces bvi0.%s" % vid1)
        assert_true(vip1 in response)
        response = self.spsessions[0].execute("show interfaces bvi1.%s" % vid2)
        assert_true(self.vip2 in response)

    def configTgNetwork(self):
        self.step.genStep("On tgc2, add a new route entry to the subnet of appliance wan side.")
        response = self.tgs_info[1]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[1]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[1]['tgsess'].execute("ip route add default via %s" % self.vip2)
        self.step.genInfo("Ip routes: %s." % self.tgs_info[1]['tgsess'].execute("ip route"))

    def restoreTgNetwork(self):
        response = self.tgs_info[1]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[1]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[1]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP5_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[1]['tgsess'].execute("ip route"))

    def test_PortFlexibilityPassThroughTunnelDualBridgeLan0Lan1WithVlanInterfaceToWan1Wan0WithVlanInterface(self):
        self.systemVxoaPassThroughTunnelTemp()
