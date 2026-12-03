import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.port_flexibility2_1,
    pytest.mark.TestPortFlexibilityPassThroughTunnelBridgeLan0WithSecondaryInterfaceToWan0WithSecondaryInterface,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityPassThroughTunnelBridgeLan0WithSecondaryInterfaceToWan0WithSecondaryInterface(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-3860:Single Brige Mode - Lan0, LAN-If with secondary interface to WAN0, Wan-If with secondary interface
    author: xtu
    """

    def init_sps(self):
        self.spa = 'c'
        self.other = 'tgd' #auto-tgd, just for tunnel name

    def init(self):
        self.target_mode = 'bridge'
        self.tgs_info = createSpecificTgInfos(["tgc", "tgd"]) # This name is from Components section
        self.wanIPs = [["", self.tb_para['TG4_DPIP']]]
        self.tgdpIPs = [[self.tb_para['TG3_DPIP'], self.tb_para['TG4_DPIP']]]

    def getOrigModeConfig(self):
        return ["no interface bvi0:1"] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']

    def switchMode(self):
        ip1 = self.tb_para['SP3_APPIP']
        self.sec_ip = "%s%s" % (re.findall(r'.*\.', ip1)[0], int(re.findall(r'\d+$', ip1)[0]) + 1)
        sec_nh = re.findall(r'.*\.', ip1)[0] + '1'
        self.wanIPs[0][0] = self.sec_ip

        self.spsessions[0].execute("no interface bvi1")
        self.spsessions[0].execute("interface bvi0:1 ip address %s /24 nexthop %s" % (self.sec_ip, sec_nh))
        time.sleep(10)
        self.spsessions[0].execute("interface bvi0:1 inbound-max-bw 0")
        self.spsessions[0].execute("interface bvi0:1 outbound-max-bw 4000")
        self.spsessions[0].execute("write memory")

        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'bridge')
        assert_true(ip1 in sys_info['IP Address (bvi0)'])

        response = self.spsessions[0].execute("show interfaces bvi0")
        assert_true(self.sec_ip in response)

    def configTgNetwork(self):
        self.step.genStep("On tgc, add a new route entry to the subnet of appliance wan side.")
        response = self.tgs_info[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.sec_ip)
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))

    def restoreTgNetwork(self):
        response = self.tgs_info[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP3_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))

    def after(self):
        self.reboot_required = True

    def test_PortFlexibilityPassThroughTunnelBridgeLan0WithSecondaryInterfaceToWan0WithSecondaryInterface(self):
        self.systemVxoaPassThroughTunnelTemp()
