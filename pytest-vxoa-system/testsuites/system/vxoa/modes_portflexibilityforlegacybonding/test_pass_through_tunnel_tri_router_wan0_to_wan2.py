import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.port_flexibility2_2,
    pytest.mark.TestPortFlexibilityPassThroughTunnelTriRouterWan0ToWan2,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityPassThroughTunnelTriRouterWan0ToWan2(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-3830:Tri Router Mode WAN0 To WAN2
    author: xtu
    """

    def init_sps(self):
        self.spa = 'c'
        self.other = 'tgd' #auto-tgd, just for tunnel name

    def init(self):
        self.target_mode = 'router'
        self.tgs_info = createSpecificTgInfos(["tgg", "tgd"]) # This name is from Components section
        self.wanIPs = [[self.tb_para['SP13_APPIP'], self.tb_para['TG4_DPIP']]]
        self.tgdpIPs = [[self.tb_para['TG7_DPIP'], self.tb_para['TG4_DPIP']]]

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']

    def switchMode(self):
        ip1 = self.tb_para["SP3_APPIP"]
        nexthop1 = re.findall(r'.*\.', ip1)[0] + '1'
        ip2 = self.tb_para["SP5_APPIP"]
        nexthop2 = re.findall(r'.*\.', ip2)[0] + '1'
        ip3 = self.tb_para["SP13_APPIP"]
        nexthop3 = re.findall(r'.*\.', ip3)[0] + '1'

        self.configureRouteMode(self.spsessions[0], [ip1, ip2, ip3], [nexthop1, nexthop2, nexthop3], ['wan0', 'wan1', "wan2"])
        self.spsessions[0].execute("write memory")

        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'router')
        assert_true(ip1 in sys_info['IP Address (wan0)'])
        assert_true(ip2 in sys_info['IP Address (wan1)'])
        assert_true(ip3 in sys_info['IP Address (wan2)'])

    def after(self):
        self.reboot_required = True

    def test_PortFlexibilityPassThroughTunnelTriRouterWan0ToWan2(self):
        self.systemVxoaPassThroughTunnelTemp()
