import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.TestBioTwoPrimaryHaVerifyTunnelBetween819And817,
    pytest.mark.skip()
]
class TestBioTwoPrimaryHaVerifyTunnelBetween819And817(SystemVxoaPathCharTemp, TestCase):
    """
    Create BIO with two interfaces MPLS and Internet as primary and HA bonding policy.
    Apply the overlay to appliance running latest 8.1.9 on one side and latest 8.1.7 on other side
    Send tcpperf traffic through tunnels and stop after 1 min.
    Once the traffic is stopped verify that TX state of sending appliance should be Short Idle and RX state should be Idle for all three tunnels.
    Check that 'Path pkt TX' increases by 2 and 'Path pkt RX' increments by 1 every 1 min.
    author: shchen
    """

    def init(self):
        self.spa_test_version1 = '8.1.9'
        self.spb_test_version1 = '8.1.7'
        self.bonding_policy = 1
        self.overlay_name = "pri_ha"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        if (self.spa_test_version1 in self.getCurrentVersion(self.spsessions[0])):
            pass
        else:
            self.step.genStep("Upgrade SPA version to %s" % self.spa_test_version1)
            self.upgradeSP(self.spsessions[0], self.spa_test_version1)

        if (self.spb_test_version1 in self.getCurrentVersion(self.spsessions[1])):
            pass
        else:
            self.step.genStep("Upgrade SPB version to %s" % self.spb_test_version1)
            self.upgradeSP(self.spsessions[1], self.spb_test_version1)
        time.sleep(5)
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.startOverlayManager()
        self.configOverlay()
        self.circ_tag = 0
        self.step.genStep("Send tcpperf traffic and stop after 1 min.")
        self.sendIperfTraffic()
        time.sleep(65)
        self.step.genStep("Stop the traffic, verify TX state is Short Idle, RX state is Idle and check Path pkt TX and Path pkt RX is increased.")
        self.abortSendTrafficsByIperf()
        time.sleep(5)
        self.verifyPathchar(self.spsessions[0], txstate="Short Idle")

    def test_BioTwoPrimaryHaVerifyTunnelBetween819And817(self):
        self.systemVxoaPathCharTemp()

    def sendIperfTraffic(self):
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf3 -s -p 2481 &')
        self.tga['tgsess'].execute('nohup iperf3 -c  %s -t 100 -b 4.000000M -l 8K -p 2481 &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])

    def abortSendTrafficsByIperf(self):
        self.tga['tgsess'].execute("killall iperf3")
        self.tgb['tgsess'].execute("killall iperf3")



    def verifyPathchar(self,spsession, veriType=None, txstate="Send",rxstate="Receive",pathstate="Default"):
        """
        Verify pathchar or fastfail.
        :param veriType:fastfail or None(path-char)
        :param txstate:spa's path-char TXstateCur
        :param pathstate:If version was 8.1.7, it can't verify pathchar, pathsate is Default
        :return:
        """
        othersession = self.spsessions[1] if spsession == self.spsessions[0] else self.spsessions[0]
        if (self.overlayType == None):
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

            self.step.genStep("Verify pathchar on tunnel %s" % tunnelname)
            spsession.execute("no cli session paging enable")
            tmp = spsession.execute("show int tunnel %s pathchar" % tunnelname)
            if ("8.1.7" in self.getCurrentVersion(spsession)):
                if (i == 0):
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
                bTXstateCur = re.findall(r'Path RX state:(.*[\w\d])', btmp)[0]
                bRXstateCur = re.findall(r'Path RX state:(.*[\w\d])', btmp)[0]

                # assert_equal(aTXstateCur, txstate)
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

                self.step.genInfo("Check that 'Path pkt TX' increases by 2 and 'Path pkt RX' increments by 1 every 1 min.")
                while self.circ_tag < 3:
                    ptmp = spsession.execute("show int tunnel %s pathchar" % tunnelname)
                    # p = ' '.join(tmp1.split())
                    self.ori_txpacket = re.findall(r'Path pkt TX:(.*[\w\d])', ptmp)[0]
                    self.ori_rxpacket = re.findall(r'Path pkt RX:(.*[\w\d])', ptmp)[0]
                    time.sleep(62)
                    ktmp = spsession.execute("show int tunnel %s pathchar" % tunnelname)
                    # k = ' '.join(tmp.split())
                    self.curr_txpacket = re.findall(r'Path pkt TX:(.*[\w\d])', ktmp)[0]
                    self.curr_rxpacket = re.findall(r'Path pkt RX:(.*[\w\d])', ktmp)[0]
                    assert_true((int(self.curr_txpacket) - int(self.ori_txpacket)), 2)
                    assert_true((int(self.curr_rxpacket) - int(self.ori_rxpacket)), 1)

                    self.circ_tag = self.circ_tag + 1

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.upgradeSP(self.spsessions[0], self.spa_current_version)
            self.upgradeSP(self.spsessions[1], self.spb_current_version)
            if (self.spa_current_version in self.getCurrentVersion(self.spsessions[0])):
                pass
            else:
                self.step.genStep("Restore again, SPA version to %s" % self.spa_current_version)
                self.upgradeSP(self.spsessions[0], self.spa_current_version)

            if (self.spb_current_version in self.getCurrentVersion(self.spsessions[1])):
                pass
            else:
                self.step.genStep("Restore again, SPB version to %s" % self.spb_current_version)
                self.upgradeSP(self.spsessions[1], self.spb_current_version)
            rmWanemDelay(self.wanemsessions[0])
            rmWanemDelay(self.wanemsessions[1])
            closeWanemCliSession(self.wanemsessions[0])
            closeWanemCliSession(self.wanemsessions[1])
            #self.__abortSendTrafficsByIperf()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)







