import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_brownout_blackout,
    pytest.mark.datapath_brownout_blackout,
    pytest.mark.test_mos_trends_should_not_larger_than_max
]
class TestMosTrendsShouldInRange(SystemVxoaBrownoutBlackoutTemp,TestCase):
    """
    VXOA-48472:Verify MOS Trends should not larger than max 4.4
    author: Roxanne
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "two_pri_links"
        self.isBrownout = True
        self.delay_jitter_loss = "50 0 2"
        self.mos_max_value = ["4.4"]

    def test_mos_trends_should_not_larger_than_max(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.configOverlayWithTwoPrimaryAndBrownout()
        self.verifyMOSValue(self.mos_max_value)

        self.sendIperfTraffic()
        self.configureDelayJitterLossOnWanem()
        self.tunnel_id = self.getTunnelID(self.tunnel_mpls)
        self.tunnel_internet_id = self.getTunnelID(self.tunnel_internet)
        self.verifyDelayJitterLossIntroduced(False)

        self.mos_value = ["3.5", "4.4"]
        self.verifyMOSValue(self.mos_value)

        self.removeWanemLatencyJitterLoss()
        self.verifyDelayJitterLossIntroduced(True)
        self.verifyMOSValue(self.mos_max_value)

    def __getTunnelByOverlay(self, spsession, overlay):
        ret = spsession.execute("show tunnel %s" % overlay)
        name = re.findall("%s\((.*\))" % overlay, ret)[0].split(")")[0]
        return name

    def verifyMOSValue(self, exp_mos):
        self.step.genStep("Verify mos value in both directions of tunnel")
        # applianceA: mpls, intert
        # applianceB: mpls, intert
        # get tunnel name: tunnel_477
        tunnel1 = "to_%s_MPLS-MPLS" % self.sps[1]['name'].upper()
        tunnel2 = "to_%s_Internet-Internet" % self.sps[1]['name'].upper()
        for i in range(2):
            if i == 1:
                tunnel1 = "to_%s_MPLS-MPLS" % self.sps[0]['name'].upper()
                tunnel2 = "to_%s_Internet-Internet" % self.sps[0]['name'].upper()

            tunnel = self.__getTunnelByOverlay(self.spsessions[i], tunnel1)
            actual_mos_tunnel1 = self.getAverageMOSValue(tunnel, self.sps[i])
            self.compareActualMosValueWithExpectedValue(exp_mos, actual_mos_tunnel1)
            tunnel = self.__getTunnelByOverlay(self.spsessions[i], tunnel2)
            actual_mos_tunnel2 = self.getAverageMOSValue(tunnel, self.sps[i])
            self.compareActualMosValueWithExpectedValue(exp_mos, actual_mos_tunnel2)

    def compareActualMosValueWithExpectedValue(self, exp_mos, act_mos):
        if len(exp_mos) == 1:
            assert_true(0 <= float(exp_mos[0]) - act_mos < 0.7)
        else:
            assert_true(float(exp_mos[0]) <= act_mos <= float(exp_mos[1]))

    def getAverageMOSValue(self, tunnel_name, sp):
        """
        Get average mos value by post
        :param tunnel_name: tunnel_xxx1, like tunnel_478
        :return: average mos value
        """
        mos_value = 0.00
        for j in range(10):
            k = appliancePostBySp(RestURL.REALTIME_STATS, {"type": "tunnel", "name": tunnel_name, "filter": "0"}, sp)
            mos_value += k['MOS'][0][1]
            time.sleep(5)
        mos_average = mos_value / 1000
        self.step.genInfo("Tunnel:%s -MOS average: %s" % (tunnel_name, mos_average))
        return mos_average

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            deleteTunnel(self.spsessions)
            rmWanemDelay(self.wanemsessions[0])
            closeWanemCliSession(self.wanemsessions[0])
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
