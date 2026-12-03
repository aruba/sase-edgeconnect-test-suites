import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.pttunnel_2,
    pytest.mark.test_pass_through_tunnel_dual_inline_route_wan1_lan0_with_change_tcpmss,
    pytest.mark.running_on_vxa_vxb_2
]
class TestPortFlexibilityPassThroughTunnelDualInlineRouteWan1Lan0WithChangeTcpmss(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    VXOA-32015: Change Max TCP MSS and test with port flexibility
    author: lyang
    """

    def init_sps(self):
        self.spa = 'a'
        self.other = 'tgb' #auto-tgb, just for tunnel name

    def init(self):
        self.target_mode = 'router-inline'
        self.tgs_info = createSpecificTgInfos(["tgl", "tgb"]) # This name is from Components section
        self.wanIPs = [[self.tb_para['SP16_APPIP'], self.tb_para['TG2_DPIP']]]
        self.tgdpIPs = [[self.tb_para['TG12_DPIP'], self.tb_para['TG2_DPIP']]]
        self.sp1_default_max_tcp_mss = '9000'
        self.sp1_max_tcp_mss = 1200

    def before(self):
        self.configMaxTcpMss(self.spsessions[0], self.sp1_max_tcp_mss)

    def after(self):
        self.configMaxTcpMss(self.spsessions[0], self.sp1_default_max_tcp_mss)

    def configMaxTcpMss(self, sps, max_tcp_mss):
        self.step.genStep('Config max-tcp-mss on appliance: %s.' % max_tcp_mss)
        if max_tcp_mss is None:
            max_tcp_mss = "9000"
        sps.execute("system max-tcp-mss %s" % max_tcp_mss)

    def getOrigModeConfig(self):
        return ['no system routing inline'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def switchMode(self):
        self.step.genStep("Pre-setup: Switch appliance to original mode - dual inline router.")

        ip1 = self.tb_para['SP16_APPIP']
        nh1 = re.findall(r'.*\.', ip1)[0] + '1'
        ip2 = self.tb_para['SP17_APPIP']
        nh2 = re.findall(r'.*\.', ip2)[0] + '1'

        self.spsessions[0].execute("system router rtr1 create interface wan0 lan")
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0" % self.tb_para['SP10_APPIP'])
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % self.tb_para['SP10_APPIP'])
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 0" % self.tb_para['SP10_APPIP'])
        self.spsessions[0].execute("system router rtr2 create interface lan0 wan")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0" % (ip1, nh1))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % ip1)
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 4000" % ip1)

        self.spsessions[0].execute("system router rtr3 create interface wan1 lan")
        self.spsessions[0].execute("system router rtr3 ip %s /24 nexthop 0.0.0.0 vlan 0" % self.tb_para['SP11_APPIP'])
        self.spsessions[0].execute("system router rtr3 ip %s inbound-max-bw 0" % self.tb_para['SP11_APPIP'])
        self.spsessions[0].execute("system router rtr3 ip %s outbound-max-bw 0" % self.tb_para['SP11_APPIP'])
        self.spsessions[0].execute("system router rtr4 create interface lan1 wan")
        self.spsessions[0].execute("system router rtr4 ip %s /24 nexthop %s vlan 0" % (ip2, nh2))
        self.spsessions[0].execute("system router rtr4 ip %s inbound-max-bw 0" % ip2)
        self.spsessions[0].execute("system router rtr4 ip %s outbound-max-bw 4000" % ip2)

        self.spsessions[0].execute("system routing inline")
        self.spsessions[0].execute("write memory")
        time.sleep(10)
        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'router-inline')
        assert_true(ip1 in sys_info['IP Address (lan0)'])
        if 'IP Address (wan0)' in sys_info:
            assert_true(self.tb_para['SP10_APPIP'] in sys_info['IP Address (wan0)'])
        else:
            assert_true(self.tb_para['SP10_APPIP'] in sys_info['IP Address (mgmt0)'])
        assert_true(ip2 in sys_info['IP Address (lan1)'])
        assert_true(self.tb_para['SP11_APPIP'] in sys_info['IP Address (wan1)'])

    def configTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; ifup eth1")

    def restoreTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; ifup eth1")

    def test_pass_through_tunnel_dual_inline_route_wan1_lan0_with_change_tcpmss(self):
        self.systemVxoaPassThroughTunnelTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            # Abort traffic and restore network configuration on TG
            if self.flow_test_required:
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
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
