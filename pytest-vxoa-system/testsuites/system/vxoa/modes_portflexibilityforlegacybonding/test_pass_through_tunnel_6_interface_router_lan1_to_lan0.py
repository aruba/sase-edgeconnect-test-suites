import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes1,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.pttunnel_1,
    pytest.mark.TestPortFlexibilityPassThroughTunnel6RouterLan1ToLan0,
    pytest.mark.running_on_vxa_vxb_2
]
class TestPortFlexibilityPassThroughTunnel6RouterLan1ToLan0(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-3945:6 WAN-If Router Mode LAN1 To LAN0
    author: ytan
    """

    def init_sps(self):
        self.spa = 'a'
        self.other = 'tgb' #auto-tgb, just for tunnel name

    def init(self):
        self.target_mode = 'router'
        self.tgs_info = createSpecificTgInfos(["tgk", "tgb"]) # This name is from Components section
        self.wanIPs = [[self.tb_para['SP16_APPIP'], self.tb_para['TG2_DPIP']]]
        self.tgdpIPs = [[self.tb_para['TG21_DPIP'], self.tb_para['TG2_DPIP']]]
        self.tgs_info[0]['datapath_ip'] = self.tb_para['TG21_DPIP']

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def switchMode(self):
        self.step.genStep("Change appliance to 6 WAN-If router.")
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
        ip6 = self.tb_para["SP18_APPIP"]
        nexthop6 = re.findall(r'.*\.', ip6)[0] + '1'

        self.configureRouteMode(self.spsessions[0], [ip1, ip2, ip3, ip4, ip5, ip6],
                                [nexthop1, nexthop2, nexthop3, nexthop4, nexthop5, nexthop6],
                                ['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])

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
        assert_true(ip6 in sys_info['IP Address (lan2)'])

    def configTgNetwork(self):
        self.step.genStep("Change tga network configuration:")
        ips = [self.tb_para["TG21_DPIP"]]
        gateways = [self.tb_para["SP17_APPIP"]]
        tgsessions = [[x for x in self.tgs_info if x['mgmt_addr'] == self.tb_para["TG21_MGMTIP"]][0]["tgsess"]]
        for i in range(len(ips)):
            self.configEth1Interface(tgsessions[i], ips[i], gateways[i])

    def restoreTgNetwork(self):
        ips = [self.tb_para["TG11_DPIP"]]
        gateways = [self.tb_para["SP11_APPIP"]]
        tgsessions = [[x for x in self.tgs_info if x['mgmt_addr'] == self.tb_para["TG21_MGMTIP"]][0]["tgsess"]]
        for i in range(len(tgsessions)):
            self.configEth1Interface(tgsessions[i], ips[i], gateways[i])

    def test_PortFlexibilityPassThroughTunnel6RouterLan1ToLan0(self):
        self.systemVxoaPassThroughTunnelTemp()

    def after(self):
        self.reboot_required = True
