import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.pttunnel_2,
    pytest.mark.TestPortFlexibilityPassThroughTunnelBridgeLan0Wan0,
    pytest.mark.running_on_vxa_vxb_2
]
class TestPortFlexibilityPassThroughTunnelBridgeLan0Wan0(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-3734:Single Bridge Mode - Lan0, LAN-If to WAN0, Wan-If
    author: ytan
    """

    def init_sps(self):
        self.spa = 'a'
        self.other = 'tgb' #auto-tgb, just for tunnel name

    def init(self):
        self.target_mode = 'bridge'
        self.tgs_info = createSpecificTgInfos(["tgj", "tgb"]) # This name is from Components section
        self.wanIPs = [[self.tb_para['SP1_APPIP'], self.tb_para['TG2_DPIP']]]
        self.tgdpIPs = [[self.tb_para['TG10_DPIP'], self.tb_para['TG2_DPIP']]]
        self.reboot_required = True

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def switchMode(self):
        interfaceNames = ["bvi0"]
        lanIfs = ["lan0"]
        wanIfs = ["wan0"]
        self.step.genStep("Change to bridge mode")
        self.spsessions[0].execute("no system mode")
        ips = [self.wanIPs[0][0]]
        nhs = [re.findall(r'.*\.', ips[0])[0] + '1']
        for i in range(len(interfaceNames)):
            self.spsessions[0].execute("interface %s ip address %s /24 nexthop %s portlist %s,%s" % (interfaceNames[i], ips[i], nhs[i], lanIfs[i], wanIfs[i]))
            self.spsessions[0].execute("system mode bridge %s inbound-max-bw 0" % (interfaceNames[i]))
            self.spsessions[0].execute("system mode bridge %s outbound-max-bw 4000" % (interfaceNames[i]))
        self.spsessions[0].execute("write memory")

    def test_PortFlexibilityPassThroughTunnelBridgeLan0Wan0(self):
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
