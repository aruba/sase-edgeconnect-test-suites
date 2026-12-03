import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_down_nexthop,
    pytest.mark.skip()
]
class TestBondedTunnelSendTraffic2Sides(SystemVxoaPathCharTemp, TestCase):
    """
    Create a bonded tunnel with two primary links,
    Admin down next hop(Set wan0/wan1 next hop empty),
    (After discussing with Snehal:make wanem loss to 100%)

    check TX failed state change to 1,
    admin up next hop, check TX failed state change back to 0,
    verify the path-char stats for underlay and overlay tunnels.
    version need beyond <redacted-ip> (VXOA-45084)
    Author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "downnexthop"
        self.ratio_low = 4
        self.ratio_high = 20
        self.delay_jitter_loss = "0 0 100"
        self.delay_jitter_loss_2 = "0 0 100"

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.configOverlay()

        self.step.genStep('1.Verify pathchar on appliance TX state is Send,RX state is receive')
        self.sendIperfTraffic()
        time.sleep(10)
        self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")
        """
        self.step.genStep('2.Verify pathchar after 3min, TX state is Short Idle,RX state is Idle')
        time.sleep(185)
        self.verifyPathchar(self.spsessions[0], txstate='Short Idle', rxstate="Idle")
        """
        self.step.genStep('3.Make wanem loss 100%(Down next hop), send traffic again.')
        #self.sendIperfTraffic()
        self.configureDelayJitterLossOnWanem()
        time.sleep(1)
        self.verifyPathcharInterfaceDown(self.spsessions[0], txstate="Send", rxstate="Idle")

        time.sleep(20)
        self.sendIperfTraffic()
        time.sleep(10)
        self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")





    def test_path_char_create_bonded_tunnel_down_nexthop(self):
        self.systemVxoaPathCharTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            rmWanemDelay(self.wanemsessions[0])
            rmWanemDelay(self.wanemsessions[1])
            closeWanemCliSession(self.wanemsessions[0])
            self.__abortSendTrafficsByIperf()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def configureDelayJitterLossOnWanem(self):
        self.step.genStep("Configure delay,jitter,loss to %s on wanem1." % self.delay_jitter_loss)
        cfgWanCloudDelayJitterLoss(self.wanemsessions[0], self.delay_jitter_loss, "0 0 0")
        cfgWanCloudDelayJitterLoss(self.wanemsessions[1], self.delay_jitter_loss_2, "0 0 0")
        #self.step.genStep("Wait for 5s.")
        #time.sleep(5)


    def verifyPathcharInterfaceDown(self,spsession, txstate="Send",rxstate="Receive"):
        """
        :param
        :param
        :return:
        """
        tunnelName = self.getTunnelByOverlay(spsession, self.tunnel_overlay)

        self.step.genStep("1.Verify Overlay %s" % tunnelName)
        spsession.execute("no cli session paging enable")
        tmp = spsession.execute("show int tunnel %s pathchar" % tunnelName)
        self.verifyPathcharDown(tmp, txstate, rxstate)

        #verify Uderlay mpls#
        if (spsession == self.spsessions[1]):
            tunnelName = self.getTunnelByOverlay(spsession, self.tunnel_mpls2)
        else:
            tunnelName = self.getTunnelByOverlay(spsession, self.tunnel_mpls)
        self.step.genStep("2.Verify MPLS-MPLS %s" % tunnelName)
        spsession.execute("no cli session paging enable")
        tmp = spsession.execute("show int tunnel %s pathchar" % tunnelName)
        self.verifyPathcharDown(tmp, txstate, rxstate)
        # verify Uderlay internet#
        if (spsession == self.spsessions[1]):
            tunnelName = self.getTunnelByOverlay(spsession, self.tunnel_internet2)
        else:
            tunnelName = self.getTunnelByOverlay(spsession, self.tunnel_internet)
        self.step.genStep("3.Verify INTERNET-INTERNET %s" % tunnelName)
        spsession.execute("no cli session paging enable")
        tmp = spsession.execute("show int tunnel %s pathchar" % tunnelName)
        self.verifyPathcharDown(tmp, txstate, rxstate)


    def verifyPathcharDown(self, tmp, txstate, rxstate):
        a = ' '.join(tmp.split())
        TXstateCur = re.findall(r'Path TX state:(.*) Path RX state:', a)[0]
        RXstateCur = re.findall(r'Path RX state:(.*) TX failed state', a)[0]
        assert_equal(TXstateCur, txstate)
        assert_equal(RXstateCur, rxstate)
        TXfailedCur = re.findall(r'TX failed state:(.*) RX failed state', a)[0]
        RXfailedCur = re.findall(r'RX failed state:(.{1}) Last data sent', a)[0]
        assert_equal(TXfailedCur, '1')
        assert_equal(RXfailedCur, '0')