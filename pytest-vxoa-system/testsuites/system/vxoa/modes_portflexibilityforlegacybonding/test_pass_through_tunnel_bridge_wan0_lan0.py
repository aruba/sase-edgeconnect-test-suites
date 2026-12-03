import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase7,
    pytest.mark.TestPortFlexibilityPassThroughTunnelBridgeWan0Lan0,
    pytest.mark.running_on_vxa_vxb_1
]
class TestPortFlexibilityPassThroughTunnelBridgeWan0Lan0(SystemVxoaPassThroughTunnelTemp, TestCase):
    """
    vxoa-3735:Single Bridge Mode - Wan0, LAN-if to LAN0, WAN-if
    author: ytan
    configure to not run for VXOA-32564
    """

    def init_sps(self):
        self.spa = 'a'
        self.other = 'tgb' #auto-tgb, just for tunnel name

    def init(self):
        self.target_mode = 'bridge'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb"]) # This name is from Components section
        self.wanIPs = [[self.tb_para['SP16_APPIP'], self.tb_para['TG2_DPIP']]]
        self.newTgdp0IP = self.drive_data['server_to_bridge_tdgp_ip'][0].strip()
        self.tgs_info[0]["datapath_ip"] = self.newTgdp0IP
        self.tgdpIPs = [[self.newTgdp0IP, self.tb_para['TG2_DPIP']]]
        self.reboot_required = True

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def configTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1; ifup eth1:1")

    def restoreTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; ifup eth1; sleep 5; ifdown eth1:1")

    def switchMode(self):
        interfaceNames = ["bvi0"]
        lanIfs = ["wan0"]
        wanIfs = ["lan0"]
        self.step.genStep("Change to bridge mode")
        self.spsessions[0].execute("no system mode")
        ips = [self.wanIPs[0][0]]
        nhs = [re.findall(r'.*\.', ips[0])[0] + '1']
        for i in range(len(interfaceNames)):
            self.spsessions[0].execute("interface %s ip address %s /24 nexthop %s portlist %s,%s" % (interfaceNames[i], ips[i], nhs[i], lanIfs[i], wanIfs[i]))
            self.spsessions[0].execute("system mode bridge %s inbound-max-bw 0" % (interfaceNames[i]))
            self.spsessions[0].execute("system mode bridge %s outbound-max-bw 4000" % (interfaceNames[i]))
        self.spsessions[0].execute("write memory")

    def test_PortFlexibilityPassThroughTunnelBridgeWan0Lan0(self):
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
