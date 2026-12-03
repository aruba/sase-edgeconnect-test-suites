import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.pttunnel_3,
    pytest.mark.TestPortFlexibilityPassThroughTunnelDualRouterWan0ToWan1WithSecondaryInterface,
    pytest.mark.running_on_vxa_vxb_2
]
class TestPortFlexibilityPassThroughTunnelDualRouterWan0ToWan1WithSecondaryInterface(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
     vxoa-3819:Dual Home Router Mode - WAN0 To WAN1 with Seondary Interface
    author: ytan
    """

    def init_sps(self):
        self.spa = 'a'
        self.other = 'tgb' #auto-tgb, just for tunnel name

    def init(self):
        self.target_mode = 'router'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb"]) # This name is from Components section
        self.wanIPs = [["", self.tb_para['TG2_DPIP']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tb_para['TG2_DPIP']]]
        self.vm_config_required = True

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def switchMode(self):
        self.step.genStep("Switch appliance server to dual router mode.")
        ip1 = self.tb_para["SP1_APPIP"]
        nexthop1 = re.findall(r'.*\.', ip1)[0] + '1'
        ip2 = self.tb_para["SP11_APPIP"]
        nexthop2 = re.findall(r'.*\.', ip2)[0] + '1'

        self.configureRouteMode(self.spsessions[0], [ip1, ip2], [nexthop1, nexthop2],['wan0', 'wan1'])

        ip21 = self.tb_para['SP11_APPIP']
        ip21_sec = "%s%s" % (re.findall(r'.*\.', ip21)[0], int(re.findall(r'\d+$', ip21)[0]) + 1)
        nh21 = re.findall(r'.*\.', ip21)[0] + '1'
        self.wanIPs[0][0] = ip21_sec

        sp_version = getApplianceVersion(self.spsessions[0])
        if sp_version.startswith('8.0'):
            self.spsessions[0].execute("interface wan1:1 ip address %s /24 nexthop %s" % (ip21_sec, nh21))
        else:
            self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop %s"  % (ip21_sec, nh21))
            self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 4000" % ip21_sec)

        self.spsessions[0].execute("write memory")
        self.reboot()
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def test_PortFlexibilityPassThroughTunnelDualRouterWan0ToWan1WithSecondaryInterface(self):
        self.systemVxoaPassThroughTunnelTemp()

    def after(self):
        self.reboot_required = True

    def configTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; ifup eth1; sleep 5;  ifdown eth1:1; ifdown eth1:2")
