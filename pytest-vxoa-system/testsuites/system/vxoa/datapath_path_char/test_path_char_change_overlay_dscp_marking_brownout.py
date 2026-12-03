import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_qos_common,
    pytest.mark.test_path_char_overlay_change_dscp_mark_brownout
]
class TestPathcharBIOChangeDscpMarkBrownout(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-47268:Create single tunnel overlay with loss brownout and dscp be; send traffic and let the tunnel brownout; change the dscp to af33; reduce loss below threshold and verify that the tunnel comes out of brownout
    author: zdai
    """

    def init(self):
        self.overlay_name = "test111"
        self.bonding_policy = 1
        self.delay_jitter_loss = "0 0 20"
        self.beyond8196 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0361')))

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.startOverlayManager(dscp="be")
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
        #self.__abortSendTrafficsByIperf()
        #time.sleep(70)
        #self.step.genStep('0.Verify pathchar after 1min TX state is Short Idle,RX state is Idle')
        #self.verifyPathchar(self.spsessions[0], txstate='Short Idle')
        self.step.genStep('1.Verify pathchar on appliance TX state is Send,RX state is receive')
        self.sendIperfTraffic()
        self.configureDelayJitterLossOnWanem()
        if self.beyond8196:
            self.verifyPathcharState(self.spsessions[0], pathState="Active")
        else:
            self.verifyPathchar(self.spsessions[0], txstate="Send")
        tunnelID = self.getTunnelID(self.tunnel_mpls)
        self.verifyDelayJitterLossIntroduced(self.spsessions[0], tunnelID)
        tunnelID_inter = self.getTunnelID(self.tunnel_internet)
        exp_link = ""
        self.step.genInfo("tunnelID:%s,tunnelID_inter:%s" % (tunnelID, tunnelID_inter))
        if int(tunnelID) > int(tunnelID_inter):
            exp_link = "0x2"
        elif int(tunnelID) < int(tunnelID_inter):
            exp_link = "0x1"
        #Verify states is BROWNOUT
        self.verifyPathchar(self.spsessions[0], veritype="tunnel_list", exp_brown_list=exp_link, exp_brown_rea=exp_link)
        self.step.genStep("Now change the BIO settings:WAN DSCP -> af33")
        mod_data = {"wanDscp": "af33"}
        self.gmsrest.updateOverlay(self.ol_id, mod_data)
        self.step.genInfo("Reduce wanem1 loss to 0%")
        rmWanemDelay(self.wanemsessions[0])
        rmWanemDelay(self.wanemsessions[1])
        time.sleep(10)
        self.delay_jitter_loss = "0 0 0"
        self.configureDelayJitterLossOnWanem()
        self.verifyDelayJitterLossIntroduced(self.spsessions[0], tunnelID)

        self.step.genInfo("Verify that the tunnel comes out of brownout")
        #self.verifyPathchar(self.spsessions[0], veritype="tunnel_list")
        tunnelName = self.getTunnelByOverlay(self.spsessions[0], self.tunnel_overlay)
        self.spsessions[0].execute("no cli session paging enable")
        self.step.genInfo("Verify tunnel state on tunnel %s" % tunnelName)
        self.spsessions[0].execute("no cli session paging enable")
        tmp = self.spsessions[0].execute("show tunnel %s" % tunnelName)
        aaa=' '.join(tmp.split())
        brown_list = re.findall(r'Tunnel brown list (.*) Tunnel green list ', aaa)[0]
        assert_equal(brown_list, '0x0')

    def test_path_char_change_overlay_dscp_marking_brownout(self):
        self.systemVxoaPathCharTemp()

    def __abortSendTrafficsByIperf(self):
        self.tga['tgsess'].execute("killall iperf3")
        self.tga['tgsess'].execute("killall iperf")
        self.tga['tgsess'].execute("killall ping")
        self.tgb['tgsess'].execute("killall iperf3")
        self.tgb['tgsess'].execute("killall iperf")
        self.tgb['tgsess'].execute("killall ping")

    def sendIperfTraffic(self):
        self.__abortSendTrafficsByIperf()
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf3 -s -p 2481 &')
        self.tga['tgsess'].execute('nohup iperf -c %s -i 1 -t 180000000 -b 10M -r -u -p 2481 &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])

    def verifyPathchar(self, spsession, txstate="Send", veritype="pathchar", exp_brown_list="0x0", exp_brown_rea="0x0"):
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

        if(veritype=="pathchar"):
            for i, tunnelname in enumerate(appliance_list):
                spsession.execute("no cli session paging enable")
                self.step.genStep("Verify pathchar on tunnel %s" % tunnelname)
                spsession.execute("no cli session paging enable")
                tmp = spsession.execute("show int tunnel %s pathchar" % tunnelname)
                if ("8.1.7" in self.getCurrentVersion(spsession)):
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

        elif(veritype=="tunnel_list"):
            spsession.execute("no cli session paging enable")
            self.step.genStep("Verify tunnel state on tunnel %s" % appliance_list[0])
            spsession.execute("no cli session paging enable")
            tmp = spsession.execute("show tunnel %s" % appliance_list[0])
            a = ' '.join(tmp.split())
            brown_list = re.findall(r'Tunnel brown list (.*) Brown reason loss ', a)[0]
            brown_rea = re.findall(r'Brown reason loss (.*) Brown reason latency', a)[0]
            assert_equal(brown_list,exp_brown_list)#'0x3'
            assert_equal(brown_rea,exp_brown_rea)#'0x3'

    def verifyPathcharState(self, spsession, pathState="Active", veritype="pathchar", exp_brown_list="0x0", exp_brown_rea="0x0"):
        # Pathchar state:Active ,short Idle, Long Idle, Down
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

        if (veritype == "pathchar"):
            for i, tunnelname in enumerate(appliance_list):
                spsession.execute("no cli session paging enable")
                self.step.genStep("Verify pathchar on tunnel %s" % tunnelname)
                spsession.execute("no cli session paging enable")
                tmp = spsession.execute("show tunnel %s pathchar-state" % tunnelname)
                actual_state = re.findall(r'Pathchar state:(.*[\w\d])', tmp)[0]
                self.step.genStep('Path TX state: expected: %s, actual: %s' % (pathState, actual_state))
                assert_true(actual_state in pathState)
                TXfailedCur = re.findall(r'TX failed state:(.*[\w\d])', tmp)[0]
                RXfailedCur = re.findall(r'RX failed state:(.{1})', tmp)[0]
                assert_equal(TXfailedCur, '0')
                assert_equal(RXfailedCur, '0')

        elif (veritype == "tunnel_list"):
            spsession.execute("no cli session paging enable")
            self.step.genStep("Verify tunnel state on tunnel %s" % appliance_list[0])
            spsession.execute("no cli session paging enable")
            tmp = spsession.execute("show tunnel %s" % appliance_list[0])
            a = ' '.join(tmp.split())
            brown_list = re.findall(r'Tunnel brown list (.*) Brown reason loss ', a)[0]
            brown_rea = re.findall(r'Brown reason loss (.*) Brown reason latency', a)[0]
            assert_equal(brown_list, exp_brown_list)  # '0x3'
            assert_equal(brown_rea, exp_brown_rea)  # '0x3'
