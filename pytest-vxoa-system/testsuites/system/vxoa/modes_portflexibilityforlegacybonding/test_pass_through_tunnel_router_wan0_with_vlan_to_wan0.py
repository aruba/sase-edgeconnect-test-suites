import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.pttunnel_3,
    pytest.mark.TestPortFlexibilityPassThroughTunnelRouterWan0WithVLANToWan0,
    pytest.mark.running_on_vxa_vxb_2
]
class TestPortFlexibilityPassThroughTunnelRouterWan0WithVLANToWan0(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-3813:Single Router Mode - WAN0 with Vlan To WAN0
    author: ytan
    """

    def init_sps(self):
        self.spa = 'a'
        self.other = 'tgb' #auto-tgb, just for tunnel name

    def init(self):
        self.target_mode = 'router'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb"]) # This name is from Components section
        self.wanIPs = [[self.tb_para['SP1_APPIP'], self.tb_para['TG2_DPIP']]]
        self.tgdpIPs = [[self.tb_para['TG1_VLANIP'], self.tb_para['TG2_DPIP']]]
        self.tgs_info[0]['datapath_ip'] = self.tb_para['TG1_VLANIP']

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def switchMode(self):

        ip = self.wanIPs[0][0]
        nextthop = re.findall(r'.*\.', ip)[0] + '1'

        vid = self.tb_para['SP10_VLANID']
        vip = self.tb_para['SP10_VLANIP']
        vnexthop = re.findall(r'.*\.', vip)[0] + '1'
        self.step.genStep("Change to route mode")
        self.spsessions[0].execute("no system mode")
        self.spsessions[0].execute("system mode router ip %s /24 nexthop %s" % (ip, nextthop))
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % ip)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 4000" % ip)
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop %s vlan %s" % (vip, vnexthop, vid))
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % vip)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 4000" % vip)
        self.spsessions[0].execute("write memory")
        self.reboot()
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def configTgNetwork(self):
        #ip route add <redacted-ip>/24 via <redacted-ip>
        self.tgs_info[0]['tgsess'].execute("ip route add %s0/24 via %s" % (re.findall(r'.*\.', self.tb_para['TG2_DPIP'])[0], self.tb_para['SP10_VLANIP']))
        self.step.genInfo(self.tgs_info[0]['tgsess'].execute("ip route"))

    def restoreTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ip route del %s0/24 via %s" % (re.findall(r'.*\.', self.tb_para['TG2_DPIP'])[0], self.tb_para['SP10_VLANIP']))
        self.step.genInfo(self.tgs_info[0]['tgsess'].execute("ip route"))

    def test_PortFlexibilityPassThroughTunnelRouterWan0WithVLANToWan0(self):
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
