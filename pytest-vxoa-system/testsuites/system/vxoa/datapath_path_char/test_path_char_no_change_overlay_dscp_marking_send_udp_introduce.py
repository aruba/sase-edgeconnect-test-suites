import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_qos_common,
    pytest.mark.test_path_char_overlay_no_change_dscp_mark_send_udp
]
class TestPathcharBIONoChangeDscpMarkSendUDP(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-47293: Change the default dscp marking for label; no change in overlay dscp defaults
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
        self.startOverlayManager(dscp="be")
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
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

        self.step.genStep("Change Overlay Manager Settings tunnel dscp")
        data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        for i, info in enumerate(data["settings"]):
            # self.step.genInfo("mode:" % data["settings"][info]["mode"])
            if (i == 0):
                data["settings"][info]["dscp"] = "cs5"
            elif (i == 1):
                data["settings"][info]["dscp"] = "af33"
            else:
                data["settings"][info]["dscp"] = "af33"
        res = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, data)
        self.__abortSendTrafficsByIperf()
        self.step.genStep('0.Verify pathchar after 5min TX state is Long Idle,RX state is Idle')
        time.sleep(400)
        self.circ_tag = 0
        if self.beyond8196:
            self.verifyPathcharState(self.spsessions[0], pathState="Long Idle")
        else:
            self.verifyPathchar(self.spsessions[0], txstate='Long Idle', rxstate="Idle")

        self.step.genStep('1.Verify pathchar on appliance TX state is Send,RX state is receive')
        self.sendIperfTraffic()
        self.configureDelayJitterLossOnWanem()
        #tunnelName = self.getTunnelByOverlay(self.spsessions[0], self.tunnel_overlay)
        #tunnelID = re.findall(r'unnel_(.*)', tunnelName)[0]
        tunnelID = self.getTunnelID(self.tunnel_mpls)
        self.verifyDelayJitterLossIntroduced(self.spsessions[0], tunnelID)
        if self.beyond8196:
            self.verifyPathcharState(self.spsessions[0], pathState="Active")
        else:
            self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")
        time.sleep(5)

    def test_path_char_no_change_overlay_dscp_marking_send_udp_introduce(self):
        self.systemVxoaPathCharTemp()

    def __abortSendTrafficsByIperf(self):
        self.tga['tgsess'].execute("killall iperf3")
        self.tga['tgsess'].execute("killall iperf")
        self.tga['tgsess'].execute("killall ping")
        self.tgb['tgsess'].execute("killall iperf3")
        self.tgb['tgsess'].execute("killall iperf")
        self.tgb['tgsess'].execute("killall ping")

    def sendIperfTraffic(self):
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf3 -s -p 2481 &')
        self.tga['tgsess'].execute('nohup iperf -c %s -i 1 -t 180000000 -b 10M -r -S 0x78 -p 2481 &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])

    def verifyPathchar(self, spsession, txstate="Send", rxstate="Receive"):
        """
        :param
        :param
        :return:
        """
        othersession = self.spsessions[1] if spsession == self.spsessions[0] else self.spsessions[0]
        if (self.overlayType == 'Cross'):
            spbTunnelList = [self.tunnel_overlay2, self.tunnel_mpls2, self.tunnel_internet2, self.tunnel_mpls_inter2,
                             self.tunnel_inter_mpls2]
            spaTunnelList = [self.tunnel_overlay, self.tunnel_mpls, self.tunnel_internet, self.tunnel_inter_mpls,
                             self.tunnel_mpls_inter]
        elif (self.overlayType == None):
            spbTunnelList = [self.tunnel_overlay2, self.tunnel_mpls2, self.tunnel_internet2]
            spaTunnelList = [self.tunnel_overlay, self.tunnel_mpls, self.tunnel_internet]

        spaTunnelName = []
        spbTunnelName = []
        for i, info in enumerate(spaTunnelList):
            tunnelName = self.getTunnelByOverlay(self.spsessions[0], info)
            spaTunnelName.append(tunnelName)
        for i, info in enumerate(spbTunnelList):
            tunnelName = self.getTunnelByOverlay(self.spsessions[1], info)
            spbTunnelName.append(tunnelName)
        appliance_list = spaTunnelName if spsession == self.spsessions[0] else spbTunnelName
        applianceb_list = spbTunnelName if spsession == self.spsessions[0] else spaTunnelName

        for i, tunnelname in enumerate(appliance_list):
            spsession.execute("no cli session paging enable")
            self.step.genStep("Verify pathchar on tunnel %s" % tunnelname)
            spsession.execute("no cli session paging enable")
            tmp = spsession.execute("show int tunnel %s pathchar" % tunnelname)
            if ("8.1.7" in self.getCurrentVersion(spsession)):
                if txstate == "Send":
                    txstate = "Default"
                if i == 0:
                    a = ' '.join(tmp.split())
                    state = re.findall(r'Path state:(.*) Feedback counters', a)[0]
                    assert_equal(state, txstate)
                else:
                    a = ' '.join(tmp.split())
                    state = re.findall(r'Path state:(.*) Feedback counters', a)[0]
                    assert_equal(state, "Default")
            else:
                a = ' '.join(tmp.split())
                aTXstateCur = re.findall(r'Path TX state:(.*) Path RX state:', a)[0]
                aRXstateCur = re.findall(r'Path RX state:(.*) TX failed state', a)[0]

                othersession.execute("no cli session paging enable")
                btmp = othersession.execute("show int tunnel %s pathchar" % applianceb_list[i])
                b = ' '.join(btmp.split())
                bTXstateCur = re.findall(r'Path RX state:(.*) TX failed state', b)[0]
                bRXstateCur = re.findall(r'Path RX state:(.*) TX failed state', b)[0]

                assert_equal(aTXstateCur, txstate)
                if (txstate == "Send"):
                    assert_equal(bRXstateCur, "Receive")
                elif (txstate == "Short Idle" or txstate == "Long Idle"):
                    assert_equal(bRXstateCur, "Idle")

                if (bTXstateCur == "Send"):
                    assert_equal(aRXstateCur, "Receive")
                elif (bTXstateCur == "Short Idle" or bTXstateCur == "Long Idle"):
                    assert_equal(aRXstateCur, "Idle")
                TXfailedCur = re.findall(r'TX failed state:(.*) RX failed state', a)[0]
                RXfailedCur = re.findall(r'RX failed state:(.{1}) Last data sent', a)[0]
                assert_equal(TXfailedCur, '0')
                assert_equal(RXfailedCur, '0')
                if (i == 0):
                # Just verify in overlay
                    tmp = self.spsessions[0].execute("show int tunnel %s stats qos be" % tunnelname)
                    c = ' '.join(tmp.split())
                    if (self.circ_tag == 0):
                        self.ori_txbyte = re.findall(r'TX bytes: (.*) TX packets: ', c)[0]
                        self.ori_txpacket = re.findall(r'TX packets: (.*) RX error correcting packets: ', c)[0]
                        self.circ_tag = self.circ_tag + 1
                    elif (self.circ_tag == 1):
                        self.step.genInfo("Verify overlay's TX bytes and TX packets increase")
                        self.curr_txbyte = re.findall(r'TX bytes: (.*) TX packets: ', c)[0]
                        self.curr_txpacket = re.findall(r'TX packets: (.*) RX error correcting packets: ', c)[0]
                        assert_true(int(self.ori_txbyte) < int(self.curr_txbyte))
                        assert_true(int(self.ori_txpacket) < int(self.curr_txpacket))
                    else:
                        self.circ_tag = self.circ_tag + 1