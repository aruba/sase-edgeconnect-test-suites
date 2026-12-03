import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_BioTwoPrimaryHaNexthopDownPathcharState
]
class TestBioTwoPrimaryHaNexthopDownPathcharState(SystemVxoaPathCharTemp, TestCase):
    """
    Create BIO with two interfaces MPLS and Internet as primary and HA bonding policy.
    Send tcpperf traffic through tunnels.
    Check the pathchar state for all the tunnels using < show int tunnel tunnel_name pathchar-state>.
    TX state of sending appliance should be Send and RX state should be Receive for all three tunnels.
    Now bring down the next hop interface and wait for 30secs. Verify that the senders TX state goes to down and Rx to idle.
    Now bring the next hop interface up and verify that the tunnel TX state goes to Send and RX state to Receive.
    author: shchen
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "pri_ha"
        self.ratio_low = 4
        self.ratio_high = 20
        self.beyond8196 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0361')))

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.startOverlayManager()
        self.configOverlay()
        self.step.genStep("Send tcpperf traffic, verify pathchar TX state is Send, RX state is Receive.")
        self.sendIperfTraffic()
        time.sleep(10)
        if self.beyond8196:
            self.verifyPathcharState(self.spsessions[0], pathState="Active")
        else:
            self.verifyPathchar(self.spsessions[0], txstate="Send")
        self.step.genStep("Bring down the nexthop interface and wait for 30secs, verify pathchar TX state is Down, RX state is Idle.")
        self.delay_jitter_loss = "0 0 100"
        self.delay_jitter_loss_2 = "0 0 100"
        self.configureDelayJitterLossOnWanem()
        time.sleep(60)
        if self.beyond8196:
            self.verifyPathcharState(self.spsessions[0], pathState="Down")
        else:
            self.verifyPathchar(self.spsessions[0], txstate="Down")
        self.step.genStep("Bring the nexthop interface up, verify pathchar TX state is Send, RX state is Receive.")
        # self.delay_jitter_loss = "0 0 0"
        # self.delay_jitter_loss_2 = "0 0 0"
        # self.configureDelayJitterLossOnWanem()
        rmWanemDelay(self.wanemsessions[0])
        rmWanemDelay(self.wanemsessions[1])
        time.sleep(60)
        self.sendIperfTraffic()
        time.sleep(10)
        if self.beyond8196:
            self.verifyPathcharState(self.spsessions[0], pathState="Active")
        else:
            self.verifyPathchar(self.spsessions[0], txstate="Send")

    def test_BioTwoPrimaryHaNexthopDownPathcharState(self):
        self.systemVxoaPathCharTemp()

    def sendIperfTraffic(self):
        self.__abortSendTrafficsByIperf()
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf3 -s -p 2481 &')
        self.tga['tgsess'].execute('nohup iperf3 -c  %s -t 100 -b 4.000000M -l 8K -p 2481 &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])

    def __abortSendTrafficsByIperf(self):
        self.tga['tgsess'].execute("killall iperf3")
        self.tga['tgsess'].execute("killall iperf")
        self.tga['tgsess'].execute("killall ping")
        self.tgb['tgsess'].execute("killall iperf3")
        self.tgb['tgsess'].execute("killall iperf")
        self.tgb['tgsess'].execute("killall ping")

    # def configureDelayJitterLossOnWanem(self):
    #     self.step.genStep("Configure delay,jitter,loss to %s on wanem1." % self.delay_jitter_loss)
    #     cfgWanCloudDelayJitterLoss(self.wanemsessions[0], self.delay_jitter_loss, "0 0 0")
    #     cfgWanCloudDelayJitterLoss(self.wanemsessions[1], self.delay_jitter_loss_2, "0 0 0")

    def verifyPathchar(self,spsession, veriType=None, txstate="Send",rxstate="Receive",pathstate="Default"):
        """
        Verify pathchar or fastfail.
        :param veriType:fastfail or None(path-char)
        :param txstate:spa's path-char TXstateCur
        :param pathstate:If version was 8.1.7, it can't verify pathchar, pathsate is Default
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
        for i,info in enumerate(spaTunnelList):
            tunnelName = self.getTunnelByOverlay(self.spsessions[0], info)
            spaTunnelName.append(tunnelName)
        for i,info in enumerate(spbTunnelList):
            tunnelName = self.getTunnelByOverlay(self.spsessions[1], info)
            spbTunnelName.append(tunnelName)
            #self.step.genInfo("Verify on spa")
        appliance_list = spaTunnelName if spsession == self.spsessions[0] else spbTunnelName
        applianceb_list = spbTunnelName if spsession == self.spsessions[0] else spaTunnelName

        for i, tunnelname in enumerate(appliance_list):
            spsession.execute("no cli session paging enable")
            if(veriType=='fastfail'):
                self.step.genStep("Verify fastfail on tunnel %s" % tunnelname)
                tmp = spsession.execute("show int tunnel %s fastfail" % tunnelName)
                if ("8.1.7" in self.getCurrentVersion(spsession)):
                    if (i == 0):
                        self.verifyFastfail(tmp, latencyExp=0, lossExp=0, jitterExp=0, settingExp="disable")
                    else:
                        # verify underlay
                        # if (self.delay_jitter_loss != "0 0 0"):
                        # if (tunnelName != self.bestLink):
                        self.verifyFastfail(tmp, latencyExp=self.latencyExp, lossExp=self.lossExp,
                                            jitterExp=self.jitterExp,
                                            statusExp="BROWNOUT")
                else:
                    #Setting: enable  Status: OK
                    self.verifyFastfail(tmp, latencyExp=self.latencyExp, lossExp=self.lossExp,
                                        jitterExp=self.jitterExp)

            else:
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
                    elif (txstate == "Down"):
                        assert_equal(bRXstateCur, "Idle")

                    if (bTXstateCur == "Send"):
                        assert_equal(aRXstateCur, "Receive")
                    elif (bTXstateCur == "Short Idle" or bTXstateCur == "Long Idle"):
                        assert_equal(aRXstateCur, "Idle")
                    TXfailedCur = re.findall(r'TX failed state:(.*) RX failed state', a)[0]
                    RXfailedCur = re.findall(r'RX failed state:(.{1}) Last data sent', a)[0]
                    assert_equal(TXfailedCur, '0')
                    assert_equal(RXfailedCur, '0')

    def getBestLink(self, spsession, overlay, linkClass=1):
        ret = spsession.execute("show tunnel %s" % overlay)
        link = ''
        if linkClass == 1:
            link = "tunnel_" + re.findall("\(%s(.*\))" % "tunnel_", ret)[0].split(")")[0]
        elif linkClass == 2:
            #Get second best link
            link = "tunnel_" + re.findall("\(%s(.*\)\(\*\)\(\$\))" % "tunnel_", ret)[0].split(")(*)($)")[0]
        return link