import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.TestBioTwoPrimaryHaMplsTunnelDownVerifyTimeoutExpiry
]
class TestBioTwoPrimaryHaMplsTunnelDownVerifyTimeoutExpiry(SystemVxoaPathCharTemp, TestCase):
    """
    Create BIO with two interfaces MPLS and Internet as primary and HA bonding policy.
    Send the iperf UDP traffic through the tunnel.
    Admin down MPLS MPLS tunnel on remote end.
    Use the command 'show int tunnel tunnel_<num> pathchar-state'.
    Verify that the 'Seq timeout expiry' is 0
    author: shchen
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "pri_ha"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.startOverlayManager()
        self.configOverlay()
        self.step.genStep("Send the iperf udp traffic.")
        self.sendIperfTraffic()
        time.sleep(5)
        self.step.genStep("Admin down MPLS_MPLS tunnel.")
        self.tunnelDown()
        time.sleep(30)
        self.step.genStep("Verify Seq timeout expiry is 0.")
        self.verifyPathchar(self.spsessions[0])

    def test_BioTwoPrimaryHaMplsTunnelDownVerifyTimeoutExpiry(self):
        self.systemVxoaPathCharTemp()

    def tunnelDown(self):
        self.step.genStep("tunnel : %s admin down" % self.tunnel_mpls)
        self.spsessions[0].execute("interface tunnel %s admin down " % self.tunnel_mpls)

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
                a = ' '.join(tmp.split())
                state = re.findall(r'Path state:(.*) Feedback counters', a)[0]
                assert_equal(state, "Default")
            else:
                # a = ' '.join(tmp.split())
                SteCur = re.findall(r'Seq timeout expiry:(.*[\w\d])', tmp)[0]
                assert_equal(SteCur, '0')



