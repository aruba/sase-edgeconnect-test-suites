import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_bridge_mode_path_char_ha_ipsec_introduce_latency
]
class TestBondedTunnelHAIpsecLatencyInBridgeMode(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45949:In bridge mode,Create a bonded tunnel with two primary links in HA mode with ipsec and introduce latency in one link, verify the pathchar stats for underlay and overlay tunnels
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "bridge_latency"
        self.delay_jitter_loss = "70 0 0"

    def systemVxoaPathCharTemp(self):
        self.target_mode = 'bridge'
        self.wanIPs = [self.tb_para["SP1_APPIP"],self.tb_para["SP3_APPIP"]]
        tg_eth1 = re.findall(r'.*\.', self.wanIPs[0])[0] + '20'
        tg_eth2 = re.findall(r'.*\.', self.wanIPs[0])[0] + '20'
        self.tgdpIPs = [tg_eth1, tg_eth2]

        self.beyond817 = compareApplianceVersion(self.spsessions[0], '8.1.9')
        self.bonding_enabled = False
        # Verify ip table when target mode is dual/tri inline router
        self.verify_ip_table = False
        self.reboot_required=True
        self.step.genStep("Get original mode configuration commands.")
        self.cmds = self.getOrigModeConfig()
        self.step.genInfo("Original mode configuration commands: %s." % self.cmds)

        # Switch appliance from current mode to target mode
        self.switchMode()

        self.step.genStep("Verify reboot is required or not: %s." % self.reboot_required)
        response = self.spsessions[0].execute("show system")
        assert_equal("REBOOT REQUIRED" in response, self.reboot_required)
        if self.beyond817:
            self.spsessions[0] = self.rebootSP(self.spsessions[0])

        self.step.genStep("Verify appliance switches to %s mode." % self.target_mode)
        self.step.genStep("Verify bonding is enabled: %s." % self.bonding_enabled)
        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(self.target_mode, sys_info['System Mode'])
        assert_equal('yes' if self.bonding_enabled else 'no', sys_info['Bonding Enabled'])

        # Verify the passthrough route tables when you are testing with dual inline router mode and above.
        # Verify the WAN0 has the lowest metric for WAN Egress traffic.
        # Enter the commands below to see the route table 400 from shell when you are first in the CLI
        # en
        # _spsshell
        # ip route show table 400
        # From vxoa 8.1.7, no longer need to enter "ip route table show 400" since this routing table has been
        # combined with both all WAN and LAN data-path routes. You can now enter "sh subnet dump" via the CLI
        if self.verify_ip_table:
            self.step.genStep(
                "Verify the passthrough route tables when testing with dual inline router mode and above.")
            self.step.genStep("Verify the WAN0 has the lowest metric for WAN Egress traffic.")
            if self.beyond817:
                response = self.spsessions[0].execute("sh subnet dump")
            else:
                applianceCliToShell(self.spsessions[0])
                response = self.spsessions[0].execute("ip route show table 400")
                applianceShellToCli(self.spsessions[0])
            pri = 10000
            interface = None
            for line in response.splitlines():
                if line.startswith("default"):
                    act_pri = int(re.findall(r'metric.*?(\d+)', line)[0])
                    if act_pri < pri:
                        pri = int(act_pri)
                        interface = re.findall(r'dev\s+([\d\w]+)', line)[0]
            assert_equal(interface, 'wan0', "The interface with the lowest metric is %s." % interface)

        self.step.genStep("Config labels on appliances")
        self.configLabelsOnSP()
        self.spsessions[0].execute("interface wan0 label 1")
        self.spsessions[0].execute("interface wan1 label 2")
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings tunnel to ipsec")
        self.startOverlayManager(mode="ipsec")
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.verifyStateStep()

    def test_bridge_mode_path_char_ha_ipsec_introduce_latency(self):
        self.systemVxoaPathCharTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')

            list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
            time.sleep(15)
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            if self.reboot_required:
                self.spsessions[0] = self.rebootSP(self.spsessions[0])
            self.restoreTgNetwork()
            rmWanemDelay(self.wanemsessions[0])
            rmWanemDelay(self.wanemsessions[1])
            closeWanemCliSession(self.wanemsessions[0])
            closeWanemCliSession(self.wanemsessions[1])
            self.__abortSendTrafficsByIperf()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def __abortSendTrafficsByIperf(self):
        self.tga['tgsess'].execute("killall iperf3")
        self.tga['tgsess'].execute("killall iperf")
        self.tga['tgsess'].execute("killall ping")
        self.tgb['tgsess'].execute("killall iperf3")
        self.tgb['tgsess'].execute("killall iperf")
        self.tgb['tgsess'].execute("killall ping")