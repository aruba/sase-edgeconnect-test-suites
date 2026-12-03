import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_mini,
    pytest.mark.test_zbf_interaction_flow_reclassification,
    pytest.mark.skip()
]
class TestZbfInteractionFlowReclassification(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-43622: Check ZFW interaction with flow re-classification
    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG1']
        self.ports = [self.drive_data['ports_business'][1]]
        self.intf_zone = {'lan0': self.zone_ids[0]}
        self.tunnelUpCount = 8
        self.apply_overlays = {self.overlays[0]: None, self.overlays[2]: None}  # Overlay Business, Business2
        self.route_priority = '20000'
        self.route_rx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[0])
        self.route_tx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[0])
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[0], self.zones[3], self.zone_ids[0], self.zone_ids[3])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'

    def sendTraffic(self):
        self.step.genStep("Send tcp traffic, src: %s, dst: %s, port: %s." % (self.src_ip, self.dst_ip, self.ports[0]))
        self.dst_sess.execute("nohup iperf -s -p %s > /dev/null &" % self.ports[0])
        self.src_sess.execute("nohup iperf -c %s -p %s -t 1200 > /dev/null &" % (self.dst_ip, self.ports[0]))

    def resetLossCounter(self):
        self.step.genStep("Reset loss counter.")
        self.spsessions[0].execute("tunbug lr")

    def getLossCounter(self):
        self.step.genStep("Get loss counter.")
        response = self.spsessions[0].execute("tunbug l0")
        return response

    def verifySecurityLoss(self):
        self.step.genStep("Verify no loss was found after the test.")
        return 'Security routing change drop' in self.getLossCounter()

    def restoreOverlayPriority(self):
        self.step.genStep("Restore the overlay Priority.")
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_PRIORITY, {"1":"1","2":"2","3":"3"})

    def flipOverlayPriority(self, priority):
        self.step.genStep("Flip priority of overlays %s." % list(self.apply_overlays.keys()))
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_PRIORITY, priority)

    def resyncAppliances(self):
        self.step.genStep("Resync appliances with the overlays changes.")
        response = getGmsRestSession(GmsRestURL.APPLIANCE)
        ids = [x['id'] for x in response]
        postGmsRestSession(GmsRestURL.APPLIANCE_RESYNC, {"ids":ids})
        self.step.genInfo("Sleep 90 seconds.")
        time.sleep(90)

    def reclassifyFlows(self):
        self.step.genStep("Reclassify current flows.")
        list(map(lambda x: appliancePostBySp(RestURL.FLOW_RECLASSIFICATION, {"spIds":[]}, x), self.sps))
        self.step.genInfo("Sleep 15 seconds.")
        time.sleep(15)

    def restore(self):
        self.restoreOverlayPriority()

    def test_zbf_interaction_flow_reclassification(self):
        """
        1. create overlay1 and overlay2 with same zones, both overlay acl matching required traffic, overlay1 has more priority. Make sure that LAN to overlay zones are allowed [bidierectional] to required traffic
        2. Apply both the overlays ecv_B and ecv_D [DUT's]
        3. Initiate a ssh session from TGD to TGB
        4. Make sure that session is succesful using overlay1 with correct zones [using flows]
        5. Now flip the priorities of overlay1 and overlay2 and do syncronize
        6. post syncronization, reclassify the flows and trigger further packets on ssh session
        7. Make sure that session is not closed and started using overlay2
        8. Repeat the case with overlay1 and overlay2 are in different zones

        Notes:
        SSH session is getting dropped, when the flow is reclassified from overlay1 to overlay2, specifically when overlay1 and overlay2 are in different zones.
        :return:
        """
        # Overlay1 and Overlay2 are in the same zones.
        self.resetLossCounter()
        self.setInterfaceZone(self.intf_zone)
        self.applyOverlays()
        self.verifyTunnelsUpCount([self.spb_session], self.tunnelUpCount, interval=10)
        time.sleep(10)
        self.sendTraffic()
        self.reclassifyFlows()
        self.verifyFlowDetail()  # After reclassify: 20000

        self.flipOverlayPriority({"1": "2", "2": "1", "3": "3"})
        self.resyncAppliances()
        self.reclassifyFlows()
        self.step.genStep("Verify flow is not dropped and starts using %s." % self.overlays[2])
        self.route_rx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[2])
        self.route_tx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[2])
        self.route_priority = '20000'
        self.verifyFlowDetail()  # 8.3.0 Need to re-send flow ******
        self.step.genStep("Verify there's no security loss.")
        assert_false('Security routing change drop' in self.getLossCounter())

        self.abortTraffic()
        self.restoreOverlayPriority()
        self.gms_rest.removeApplyOverlay()

        # Overlay1 and Overlay2 are in different zones.
        self.apply_overlays = {self.overlays[0]: None, self.overlays[1]: None}  # Overlay Business, Catchall
        self.resetLossCounter()
        self.setInterfaceZone(self.intf_zone)
        self.applyOverlays()
        self.verifyTunnelsUpCount([self.spb_session], self.tunnelUpCount, interval=10)
        time.sleep(10)
        self.sendTraffic()
        self.route_rx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[0])
        self.route_tx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[0])
        self.verifyFlowDetail()
        self.flipOverlayPriority({"1": "3", "2": "2", "3": "1"})
        self.resyncAppliances()
        self.reclassifyFlows()
        self.step.genStep("Verify new session is opened since flow takes new security policy.")
        assert_true(self.verifyFlowsCount('b', 2, ports=self.ports))
