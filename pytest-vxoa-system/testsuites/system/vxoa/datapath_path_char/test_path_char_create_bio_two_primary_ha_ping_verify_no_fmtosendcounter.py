import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.TestBioTwoPrimaryHaPingVerifyNoFMToSendCounter
]
class TestBioTwoPrimaryHaPingVerifyNoFMToSendCounter(SystemVxoaPathCharTemp, TestCase):
    """
    Create BIO with two interfaces MPLS and Internet as primary and HA bonding policy.
    Send ICMP ping through the tunnel.
    Verify that there is no 'Fast measurement to send counter' for all three tunnels (two underlays and one overlay tunnel)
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
        self.step.genStep("Send icmp ping, verify no Fast measurement to send counter.")
        self.sendIperfTraffic()
        time.sleep(10)
        if self.beyond8196:
            self.verifyPathcharState(self.spsessions[0])
        else:
            self.verifyPathchar(self.spsessions[0])
        self.abortSendTraffics()

    def test_BioTwoPrimaryHaPingVerifyNoFMToSendCounter(self):
        self.systemVxoaPathCharTemp()

    def sendIperfTraffic(self):
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send flows from tga to tgb.")
        self.tga['tgsess'].execute('nohup ping %s > /dev/null &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])

    def abortSendTraffics(self):
        self.tga['tgsess'].execute("killall ping")
        self.tgb['tgsess'].execute("killall ping")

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

            self.step.genStep("Verify pathchar on tunnel %s" % tunnelname)
            spsession.execute("no cli session paging enable")
            tmp = spsession.execute("show int tunnel %s pathchar" % tunnelname)
            if ("8.1.7" in self.getCurrentVersion(spsession)):
                a = ' '.join(tmp.split())
                state = re.findall(r'Path state:(.*) Feedback counters', a)[0]
                assert_equal(state, "Default")
            else:
                # a = ' '.join(tmp.split())
                aTXstateCur = re.findall(r'Path TX state:(.*[\w\d])', tmp)[0]
                aRXstateCur = re.findall(r'Path RX state:(.*[\w\d])', tmp)[0]


                self.step.genInfo("Verify no Fast measurement to send counter for all three tunnels.")
                ptmp = spsession.execute("show int tunnel %s pathchar" % tunnelname)
                 # p = ' '.join(tmp1.split())
                assert_false("Fast measurement to send counter" in ptmp)


                othersession.execute("no cli session paging enable")
                btmp = othersession.execute("show int tunnel %s pathchar" % applianceb_list[i])
                # b = ' '.join(btmp.split())
                bTXstateCur = re.findall(r'Path RX state:(.*[\w\d])', btmp)[0]
                bRXstateCur = re.findall(r'Path RX state:(.*[\w\d])', btmp)[0]

                assert_equal(aTXstateCur, txstate)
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
            # self.step.genInfo("Verify on spa")
        appliance_list = spaTunnelName if spsession == self.spsessions[0] else spbTunnelName
        applianceb_list = spbTunnelName if spsession == self.spsessions[0] else spaTunnelName

        for i, tunnelname in enumerate(appliance_list):
            spsession.execute("no cli session paging enable")

            self.step.genStep("Verify pathchar on tunnel %s" % tunnelname)
            spsession.execute("no cli session paging enable")

            self.step.genInfo("Verify no Fast measurement to send counter for all three tunnels.")
            ptmp = spsession.execute("show tunnel %s pathchar-state" % tunnelname)
            # p = ' '.join(tmp1.split())
            assert_false("Fast measurement to send counter" in ptmp)