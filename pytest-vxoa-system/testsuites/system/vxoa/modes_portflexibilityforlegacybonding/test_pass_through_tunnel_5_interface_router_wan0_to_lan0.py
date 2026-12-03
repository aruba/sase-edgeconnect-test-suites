import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.pttunnel_1,
    pytest.mark.TestPortFlexibilityPassThroughTunnel5RouterWan0ToLan0,
    pytest.mark.running_on_vxa_vxb_2
]
class TestPortFlexibilityPassThroughTunnel5RouterWan0ToLan0(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-3868:5 WAN-If Router Mode WAN0 To LAN0
    author: ytan
    """

    def init_sps(self):
        self.spa = 'a'
        self.other = 'tgb' #auto-tgb, just for tunnel name

    def init(self):
        self.target_mode = 'router'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb"]) # This name is from Components section
        self.wanIPs = [[self.tb_para['SP16_APPIP'], self.tb_para['TG2_DPIP']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG2_DPIP']]]
        self.vm_config_required = True

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def switchMode(self):
        self.step.genStep("Change appliance to 5 WAN-If router.")
        ip1 = self.tb_para["SP1_APPIP"]
        nexthop1 = re.findall(r'.*\.', ip1)[0] + '1'
        ip2 = self.tb_para["SP11_APPIP"]
        nexthop2 = re.findall(r'.*\.', ip2)[0] + '1'
        ip3 = self.tb_para["SP15_APPIP"]
        nexthop3 = re.findall(r'.*\.', ip3)[0] + '1'
        ip4 = self.tb_para["SP16_APPIP"]
        nexthop4 = re.findall(r'.*\.', ip4)[0] + '1'
        ip5 = self.tb_para["SP17_APPIP"]
        nexthop5 = re.findall(r'.*\.', ip5)[0] + '1'

        self.configureRouteMode(self.spsessions[0], [ip1, ip2, ip3, ip4, ip5],
                                [nexthop1, nexthop2, nexthop3, nexthop4, nexthop5],
                                ['wan0', 'wan1', 'wan2', 'lan0', "lan1"])

        self.spsessions[0].execute("write memory")

        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'router')
        if 'IP Address (wan0)' in sys_info:
            assert_true(ip1 in sys_info['IP Address (wan0)'])
        else:
            assert_true(ip1 in sys_info['IP Address (mgmt0)'])
        assert_true(ip2 in sys_info['IP Address (wan1)'])
        assert_true(ip3 in sys_info['IP Address (wan2)'])
        assert_true(ip4 in sys_info['IP Address (lan0)'])
        assert_true(ip5 in sys_info['IP Address (lan1)'])

    def configTgNetwork(self):
        self.step.genStep("On tga4, restart eth1 to restore network.")
        response = self.tgs_info[0]['tgsess'].execute("ifdown eth1; ifup eth1; sleep 5; ifdown eth1:1; ifdown eth1:2")

    def test_PortFlexibilityPassThroughTunnel5RouterWan0ToLan0(self):
        self.systemVxoaPassThroughTunnelTemp()

    def after(self):
        self.reboot_required = True
