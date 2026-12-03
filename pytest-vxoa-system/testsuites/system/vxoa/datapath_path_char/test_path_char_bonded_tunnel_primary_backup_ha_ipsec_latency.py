import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.dev_test_datapath_pathchar,
    pytest.mark.datapath_path_char_mini,
    pytest.mark.TestBondedTunnelPrimaryBackupHaIpsecLatency
]
class TestBondedTunnelPrimaryBackupHaIpsecJitter(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45893: Create bonded tunnel with one primary and one backup link in HA mode with ipsec and introduce latency in one link, verify the pathchar stats for underlay and overlay tunnels
    author: shchen
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "pbup_ha_latency"
        self.delay_jitter_loss = "50 0 0"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings tunnel mode to ipsec")
        self.startOverlayManager(mode="ipsec")
        self.configOverlayWithOnePrimary()
        self.configureDelayJitterLossOnWanem()
        self.verifyStateStep()

    def test_BondedTunnelPrimaryBackupHaIpsecLatency(self):
        self.systemVxoaPathCharTemp()

    def verifyPathchar(self,spsession, veriType=None, txstate="Send",rxstate="Receive",pathstate="Default"):
        """
        Verify pathchar or fastfail.
        :param veriType:fastfail or None(path-char)
        :param txstate:spa's path-char TXstateCur
        :param pathstate:If version was 8.1.7, it can't verify pathchar, pathsate is Default
        :return:
        """
        if (spsession == self.spsessions[1]):
            #tunnelName = self.getTunnelByOverlay(spsession, self.tunnel_overlay2)
            self.bestLink = self.getBestLink(spsession, self.tunnel_overlay2)
            #self.secondBestLink = self.getBestLink(spsession, self.tunnel_overlay2, linkClass=2)
        else:
            #tunnelName = self.getTunnelByOverlay(spsession, self.tunnel_overlay)
            self.bestLink = self.getBestLink(spsession, self.tunnel_overlay)
            #self.secondBestLink = self.getBestLink(spsession, self.tunnel_overlay, linkClass=2)

        othersession = self.spsessions[1] if spsession == self.spsessions[0] else self.spsessions[0]
        if (self.overlayType == 'Cross'):
            spbTunnelList = [self.tunnel_overlay2, self.tunnel_mpls2, self.tunnel_internet2, self.tunnel_mpls_inter2,
                         self.tunnel_inter_mpls2]
            spaTunnelList = [self.tunnel_overlay, self.tunnel_mpls, self.tunnel_internet, self.tunnel_inter_mpls,
                         self.tunnel_mpls_inter]
        elif (self.overlayType == None):
            spbTunnelList = [self.tunnel_overlay2, self.tunnel_mpls2, self.tunnel_internet2]
            spaTunnelList = [self.tunnel_overlay, self.tunnel_mpls]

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
            if (veriType == 'fastfail'):
                self.step.genStep("Verify fastfail on tunnel %s" % tunnelname)
                tmp = spsession.execute("show int tunnel %s fastfail" % tunnelname)
                if (i == 0):
                    self.verifyFastfail(tmp, latencyExp=0, lossExp=0, jitterExp=0, settingExp="disable")
                else:
                    if (self.latencyExp != 0 or self.lossExp != 0 or self.jitterExp != 0):
                        if (tunnelname != self.bestLink):  # tunnelname == self.bestLink
                            self.verifyFastfail(tmp, latencyExp=self.latencyExp, lossExp=self.lossExp,
                                                jitterExp=self.jitterExp,
                                                statusExp="BROWNOUT")
                        else:
                            self.verifyFastfail(tmp, latencyExp=self.latencyExp, lossExp=self.lossExp,
                                                jitterExp=self.jitterExp)
                    else:
                        self.verifyFastfail(tmp, latencyExp=self.latencyExp, lossExp=self.lossExp,
                                            jitterExp=self.jitterExp)

            else:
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
                    aTXstateCur = re.findall(r'Path TX state:(.*[\w\d])', tmp)[0]
                    aRXstateCur = re.findall(r'Path RX state:(.*[\w\d])', tmp)[0]
                    assert_equal(aTXstateCur, txstate)
                    othersession.execute("no cli session paging enable")
                    btmp = othersession.execute("show int tunnel %s pathchar" % applianceb_list[i])
                    # b = ' '.join(btmp.split())
                    bTXstateCur = re.findall(r'Path TX state:(.*[\w\d])', btmp)[0]
                    bRXstateCur = re.findall(r'Path RX state:(.*[\w\d])', btmp)[0]

                    if (txstate == "Send"):
                        assert_equal(bRXstateCur, "Receive")
                    elif (txstate == "Short Idle" or txstate == "Long Idle"):
                        assert_equal(bRXstateCur, "Idle")

                    if (bTXstateCur == "Send"):
                        assert_equal(aRXstateCur, "Receive")
                    elif (bTXstateCur == "Short Idle" or bTXstateCur == "Long Idle"):
                        assert_equal(aRXstateCur, "Idle")
                    TXfailedCur = re.findall(r'TX failed state:(.*[\w\d])', tmp)[0]
                    RXfailedCur = re.findall(r'RX failed state:(.{1})', tmp)[0]
                    assert_equal(TXfailedCur, '0')
                    assert_equal(RXfailedCur, '0')

    def verifyPathcharState(self, spsession, veriType=None, pathState="Active"):
        # Pathchar state:Active ,short Idle, Long Idle, Down
        if (spsession == self.spsessions[1]):
            #tunnelName = self.getTunnelByOverlay(spsession, self.tunnel_overlay2)
            self.bestLink = self.getBestLink(spsession, self.tunnel_overlay2)
            #self.secondBestLink = self.getBestLink(spsession, self.tunnel_overlay2, linkClass=2)
        else:
            #tunnelName = self.getTunnelByOverlay(spsession, self.tunnel_overlay)
            self.bestLink = self.getBestLink(spsession, self.tunnel_overlay)
            #self.secondBestLink = self.getBestLink(spsession, self.tunnel_overlay, linkClass=2)

        othersession = self.spsessions[1] if spsession == self.spsessions[0] else self.spsessions[0]
        if (self.overlayType == 'Cross'):
            spbTunnelList = [self.tunnel_overlay2, self.tunnel_mpls2, self.tunnel_internet2, self.tunnel_mpls_inter2,
                         self.tunnel_inter_mpls2]
            spaTunnelList = [self.tunnel_overlay, self.tunnel_mpls, self.tunnel_internet, self.tunnel_inter_mpls,
                         self.tunnel_mpls_inter]
        elif (self.overlayType == None):
            spbTunnelList = [self.tunnel_overlay2, self.tunnel_mpls2, self.tunnel_internet2]
            spaTunnelList = [self.tunnel_overlay, self.tunnel_mpls]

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
                tmp = spsession.execute("show int tunnel %s fastfail" % tunnelname)
                if(i==0):
                    self.verifyFastfail(tmp, latencyExp=0, lossExp=0, jitterExp=0, settingExp="disable")
                else:
                    if (self.latencyExp != 0 or self.lossExp != 0 or self.jitterExp != 0):
                        if (tunnelname != self.bestLink):  # tunnelname == self.bestLink
                            self.verifyFastfail(tmp, latencyExp=self.latencyExp, lossExp=self.lossExp,
                                                jitterExp=self.jitterExp,
                                                statusExp="BROWNOUT")
                        else:
                            self.verifyFastfail(tmp, latencyExp=self.latencyExp, lossExp=self.lossExp,
                                                jitterExp=self.jitterExp)
                    else:
                        self.verifyFastfail(tmp, latencyExp=self.latencyExp, lossExp=self.lossExp,
                                            jitterExp=self.jitterExp)

            else:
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