import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.port_flexibility2_1,
    pytest.mark.TestPortFlexibilityPassThroughTunnelBridgeLan0WithVlanInterfaceToWan0WithVlan,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityPassThroughTunnelBridgeLan0WithVlanInterfaceToWan0WithVlan(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-3935:Single Brige Mode - Lan0, LAN-If with VLAN interface to WAN0, Wan-If with VLAN interface
    author: xtu
    """

    def init_sps(self):
        self.spa = 'c'
        self.other = 'tgd' #auto-tgd, just for tunnel name

    def init(self):
        self.target_mode = 'bridge'
        self.tgs_info = createSpecificTgInfos(["tgc", "tgd"]) # This name is from Components section
        self.tgs_info[0]['datapath_ip'] = self.tb_para['TG7_VLANIP']
        self.wanIPs = [[self.tb_para['SP3_VLANIP'], self.tb_para['TG4_DPIP']]]
        self.tgdpIPs = [[self.tb_para['TG7_VLANIP'], self.tb_para['TG4_DPIP']]]

    def getOrigModeConfig(self):
        return ['no interface bvi0.%s' % self.tb_para['SP3_VLANID']] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']

    def switchMode(self):
        ip1 = self.tb_para['SP3_APPIP']
        vid1 = self.tb_para['SP3_VLANID']
        self.vip1 = self.tb_para['SP3_VLANIP']
        vnh1 = re.findall(r'.*\.', self.vip1)[0] + '1'

        self.spsessions[0].execute("no interface bvi1")
        self.spsessions[0].execute("interface bvi0.%s ip address %s /24 nexthop %s" % (vid1, self.vip1, vnh1))
        time.sleep(10)
        self.spsessions[0].execute("interface bvi0.%s inbound-max-bw 0" % vid1)
        self.spsessions[0].execute("interface bvi0.%s outbound-max-bw 4000" % vid1)
        self.spsessions[0].execute("write memory")

        sys_info = getSystemInfo(self.spsessions[0])
        assert_true(ip1 in sys_info['IP Address (bvi0)'])

        response = self.spsessions[0].execute("show interfaces bvi0.%s" % vid1)
        assert_true(self.vip1 in response)

    def configTgNetwork(self):
        self.step.genStep("On tgc, add a new route entry to the subnet of appliance wan side.")
        response = self.tgs_info[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.vip1)
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))

    def restoreTgNetwork(self):
        response = self.tgs_info[0]['tgsess'].execute("ip route")
        list(map(lambda x: self.tgs_info[0]['tgsess'].execute("ip route del %s" % x), [x for x in response.splitlines() if 'default via' in x]))
        self.tgs_info[0]['tgsess'].execute("ip route add default via %s" % self.tb_para['SP3_APPIP'])
        self.step.genInfo("Ip routes: %s." % self.tgs_info[0]['tgsess'].execute("ip route"))

    def after(self):
        self.reboot_required = True

    def test_PortFlexibilityPassThroughTunnelBridgeLan0WithVlanInterfaceToWan0WithVlan(self):
        self.systemVxoaPassThroughTunnelTemp()
