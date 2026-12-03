import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_qos_common,
    pytest.mark.test_path_char_overlay_change_dscp_mark_reboot
]
class TestPathcharBIOChangeDscpMarkReboot(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-47267: Create a tunnel and send traffic with dscp marking. Now reboot one side of appliance and see if stats are correct
    author:zdai
    """

    def init(self):
        self.overlay_name = "test111"
        self.bonding_policy = 1
        self.delay_jitter_loss = "100 50 10"
        self.beyond8196 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0361')))

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': True,  # Blackout:False ; Brownout:True
                'brownoutThresholds': {'loss': 2, 'latency': 0, 'jitter': 0},
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]],
                                         self.wan_labels[self.drive_data['wan_labels'][1]]],
                             "backup": [],
                             "multiCrossConnect": self.multiCrossConnect
                             },
                "boostTraffic": True,
                "lanDscp": "trust-lan",
                "wanDscp": "be",
                "trafficClass": "3"
                }
        self.configOverlay(data)
        self.startOverlayManager(dscp="be")

        self.sendIperfTraffic()
        self.configureDelayJitterLossOnWanem()
        time.sleep(5)
        if self.beyond8196:
            self.verifyPathcharState(self.spsessions[0], pathState="Active")
        else:
            self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")
        #tunnelName = self.getTunnelByOverlay(self.spsessions[0], self.tunnel_overlay)
        tunnelID = self.getTunnelID(self.tunnel_mpls)
        self.verifyDelayJitterLossIntroduced(self.spsessions[0], tunnelID)
        self.__abortSendTrafficsByIperf()
        #Reboot the remote end appliance
        self.__rebootSP(self.spsessions[1])
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        #After reboot, verify that the latency, loss, jitter stats are correct
        #tunnelName = self.getTunnelByOverlay(self.spsessions[0], self.tunnel_overlay)
        #tunnelID= self.__getTunnelID(tunnelName)
        self.verifyDelayJitterLossIntroduced(self.spsessions[0], tunnelID)

    def test_path_char_config_overlay_dscp_marking_reboot(self):
        self.systemVxoaPathCharTemp()

    def __rebootSP(self, sphandle):
        spsession = sphandle
        spsession.execute('config t')
        spsession.execute('write mem')
        time.sleep(2)
        spsession.execute('reboot')
        self.step.genInfo(" Waiting SP1 rebooting .... ")
        time.sleep(120)
        spsession.close()

    def sendIperfTraffic(self):
        self.__abortSendTrafficsByIperf()
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf3 -s -p 2481 &')
        self.tga['tgsess'].execute('nohup iperf -c %s -i 1 -t 180000000 -b 10M -r -p 2481 &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])

    def __abortSendTrafficsByIperf(self):
        self.tga['tgsess'].execute("killall iperf3")
        self.tga['tgsess'].execute("killall iperf")
        self.tga['tgsess'].execute("killall ping")
        self.tgb['tgsess'].execute("killall iperf3")
        self.tgb['tgsess'].execute("killall iperf")
        self.tgb['tgsess'].execute("killall ping")