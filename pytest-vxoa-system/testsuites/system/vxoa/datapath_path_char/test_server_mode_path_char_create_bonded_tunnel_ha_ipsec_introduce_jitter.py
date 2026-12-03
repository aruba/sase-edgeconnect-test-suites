import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_server_mode_path_char_ha_ipsec_introduce_jitter,
    pytest.mark.skip()
]
class TestBondedTunnelHAIpsecJitterInServerMode(SystemVxoaPathCharTemp, TestCase):
    """
    In server mode
    Create a bonded tunnel with two primary links in HA mode with ipsec and introduce jitter in one link.
    verify the pathchar stats for underlay and overlay tunnels.
    version need beyond <redacted-ip> (VXOA-45084)
    Author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "server_ha_ji"
        self.delay_jitter_loss = "0 50 0"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.target_mode = 'server'
        self.lanIPs = [(lab_credentials.get('ip_1327')), (lab_credentials.get('ip_1336'))]
        self.beyond817 = compareApplianceVersion(self.spsessions[0], '8.1.8')
        self.bonding_enabled = False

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

        self.step.genStep("Config labels on appliances")
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec")
        self.startOverlayManager(mode="ipsec")
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.step.genStep('1.Verify pathchar on appliance TX state is Send,RX state is receive')
        self.sendIperfTraffic()
        time.sleep(10)
        self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")
        self.step.genStep('2.Verify pathchar after 1min, TX state is Short Idle,RX state is Idle')
        time.sleep(65)
        self.verifyPathchar(self.spsessions[0], txstate='Short Idle', rxstate="Idle")
        self.step.genStep('3.Verify pathchar send traffic again, TX state is Send,RX state is Receive')
        self.sendIperfTraffic()
        time.sleep(10)
        self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")
        self.step.genStep('4.Verify pathchar after 6min TX state is Long Idle,RX state is Idle')
        time.sleep(370)
        self.verifyPathchar(self.spsessions[0], txstate='Long Idle', rxstate="Idle")
        self.step.genStep('5.Verify pathchar send traffic again, TX state is Send,RX state is Receive')
        self.sendIperfTraffic()
        time.sleep(10)
        self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")



    def test_server_mode_path_char_create_bonded_tunnel_ha_ipsec_introduce_jitter(self):
        self.systemVxoaPathCharTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
            time.sleep(15)
            self.spsessions[0]=self.rebootSP(self.spsessions[0])
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            if self.reboot_required:
                self.spsessions[0] = self.rebootSP(self.spsessions[0])
            rmWanemDelay(self.wanemsessions[0])
            rmWanemDelay(self.wanemsessions[1])
            closeWanemCliSession(self.wanemsessions[0])
            closeWanemCliSession(self.wanemsessions[1])
            # self.__abortSendTrafficsByIperf()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()

            # Restore vm configuration
            # self.restoreVmNetwork()
            # time.sleep(100)

            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x]

    def switchMode(self):
        self.step.genStep("Switch appliance from Inline Router to Server mode.")
        self.spsessions[0].execute("no system routing inline")
        self.spsessions[0].execute("system mode server")
        self.spsessions[0].execute("write memory")
        self.spsessions[0] = self.rebootSP(self.spsessions[0])
        #self.restoreVmNetwork()
        #self.sps[0]['mgmt_addr'] = str(dict(ApMgmGlobals.getApplianceByIndex(self.spa))['mgmt_addr'])
        self.spsessions[0].close()
        time.sleep(100)
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.reboot_required = True

    """
    # Overload the 'changeVmNic' method to change network lable on vm
    # - used in convertion between server and other modes
    def changeVmNic(self, enable_server_mgmt0=True):
        self.step.genStep("Login host via vsphere client.")
        self.vmInst.vSphereLogin()
        vm_name = self.drive_data['vm_name'][0]
        # "wan0-vxa" is for server mode mgmt0
        # "VM Network" is for bridge/router/inline-router mode mgmt0
        network_name = self.drive_data['vm_network_label'][0] if enable_server_mgmt0 else \
        self.drive_data['vm_network_label'][1]
        self.step.genStep(
            "On vsphere client, configure vm '%s' mgmt0 network label to '%s'." % (vm_name, network_name))
        self.vmInst.changeVmNic(vm_name, network_name)
        self.step.genInfo("Sleep 90 seconds.")
        time.sleep(90)
        self.step.genStep("Disconnect vSphere host.")
        self.vmInst.disconnectHost()

    # Overload the 'configVmNetwork' method to config network on vm
    def configVmNetwork(self):
        self.changeVmNic(False)

    # Overload the 'restoreVmNetwork' method to restore network on vm
    def restoreVmNetwork(self):
        self.changeVmNic(True)
    """

    def rebootSP(self, sphandle):
        self.spsessions[0] = sphandle
        self.spsessions[0].execute('config t')
        self.spsessions[0].execute('write mem')
        time.sleep(2)
        self.spsessions[0].execute('reboot')
        self.step.genInfo(" Waiting SP1 rebooting .... ")
        time.sleep(120)
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        out2 = self.spsessions[0].execute('show version')
        self.step.genInfo(out2)
        return self.spsessions[0]