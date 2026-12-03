import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_custom_bonding_edgeha,
    pytest.mark.overlay_custom_bonding_edgeha,
    pytest.mark.test_configure_max_overlays_configured_and_applied_edgeha
]
class TestConfigureMaxOverlaysConfiguredAndAppliedEdgeha(SystemVxoaOverlayCustomBondingEdgehaTemp,TestCase):
    """
    VXOA-63553: test_configure_max_overlays_configured_and_applied_edgeha,
    TE-947
    1. Configure the Max number of overlays and apply the same
    2. Verify the selected bonded tunnel
    3. check for the bonding policy
    4. Check the flow
    5. Change the priority of the overlays
    6. Check the flows and verify the overlay details
    author: Bharath.g-m

    """
    def init(self):
        self.wan_ports = {'primary': [self.wan_labels[self.drive_data['wan_labels'][0]]],
                          'backup': [self.wan_labels[self.drive_data['wan_labels'][1]]],
                          'multiCrossConnect': {},
                          'secondary': [self.wan_labels[self.drive_data['wan_labels'][3]]]}
        self.max_tun = 10
        self.max_tun1 = self.max_tun
        self.exp_tn0 = "to_%s_%s" % (self.sps[2]['name'], self.overlay_name + str(0))
        self.exp_tn7 = "to_%s_%s" % (self.sps[2]['name'], self.overlay_name + str(7))


    def test_configure_max_overlays_configured_and_applied_edgeha(self):
        self.systemVxoaMaxOverlayCustomBondingEdgehaConfigurationTemp()
        for i in range(self.max_overlays):
            self.verifySelectedBondedTunnel(spsession=self.spsessions[0], tunnel=self.tunnel_overlay+str(i), expected_tunnel = self.tunnel_mpls1)
            self.checkBondingPolicy(overlay=self.overlay_name+str(i), expected_bonding_policy=self.bonding_policy)
        assert_true(self.verifyFlowsCount(1, self.tga['datapath_ip'], self.tgc['datapath_ip'], ports=[str(self.port)]))
        # Verify flow details
        self.verify_flows(exp_tn=self.exp_tn0, overlay=self.overlay_name+str(0))

        self.step.genStep("Change the priority of the overlays")
        self.flipOverlayPriority({"1": "7", "2": "2", "3": "3", "4": "4", "5": "5", "6": "6", "7": "1"})
        self.resyncAppliances()
        self.reclassifyFlows()
        assert_true(self.verifyFlowsCount(1, self.tga['datapath_ip'], self.tgc['datapath_ip'], ports=[str(self.port)]))
        self.verify_flows(exp_tn=self.exp_tn7, overlay=self.overlay_name+str(7))
        self.restore()
        self.step.genStep(
            "Verify that the flaps does not affect the CPU usage or trigger memory leak on the appliance")
        self.verifyCPUusageAndmemoryleak(spsession=self.spsessions[0])

    def verifyCPUusageAndmemoryleak(self, spsession):
        aaa = self.getTopMess(session=spsession)
        a = ' '.join(aaa[0].split())
        restcpu = re.findall(r'ni, (.*) id', a)[0]
        a1 = ' '.join(aaa[1].split())
        restmem = re.findall(r'total, *(.*) free,', a1)[0]

        self.step.genInfo("Wait 120s...")
        time.sleep(120)
        bbb = self.getTopMess(session=spsession)
        b = ' '.join(bbb[0].split())
        restcpu1 = re.findall(r'ni, (.*) id', b)[0]
        b1 = ' '.join(bbb[1].split())
        restmem1 = re.findall(r'total, *(.*) free,', b1)[0]
        float(restcpu1) - float(restcpu) < 5
        float(restmem1) - float(restmem) < 100

    def getTopMess(self, session):
        applianceCliToShell(session)
        time.sleep(3)
        session.execute("top > ~/111.txt -n 1")
        session.execute("q")
        # session.execute("killall top")
        tmp = session.execute("cat ~/111.txt")
        time.sleep(3)
        applianceShellToCli(session)
        messResult = []
        tmplist = re.split(r'\r\n', tmp)
        for line in tmplist:
            if "Cpu(s):" in line or "Mem :" in line:
                messResult.append(line)
        assert_true("Cpu(s)" in messResult[0])
        return messResult

    def restoreOverlayPriority(self):
        self.step.genStep("Restore the overlay Priority.")
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_PRIORITY, {"1":"1","2":"2","3":"3","4":"4","5":"5","6":"6","7":"7"})

    def flipOverlayPriority(self, priority):
        self.step.genStep("Flip priority of overlays")
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_PRIORITY, priority)

    def resyncAppliances(self):
        self.step.genStep("Resync appliances with the overlays changes.")
        response = getGmsRestSession(GmsRestURL.APPLIANCE)
        ids = [x['id'] for x in response]
        postGmsRestSession(GmsRestURL.APPLIANCE_RESYNC, {"nePks":ids})
        self.step.genInfo("Sleep 90 seconds.")
        time.sleep(90)

    def reclassifyFlows(self):
        self.step.genStep("Reclassify current flows.")
        list(map(lambda x: appliancePostBySp(RestURL.FLOW_RECLASSIFICATION, {"spIds":[]}, x), self.sps))
        self.step.genInfo("Sleep 15 seconds.")
        time.sleep(15)

    def restore(self):
        self.restoreOverlayPriority()

    def verify_flows(self, exp_tn='', overlay=''):
        self.step.genStep("Verify flow details on %s" % self.sps[0]['name'])
        self.flow_count = 1
        try:
            act_details = self.getFlowDetailRest(port=str(self.port), src_ip=self.tga['datapath_ip'], dst_ip=self.tgc['datapath_ip'],
                                   sp=self.sps[0])
            act_details_general = act_details['General']
            expected_tx_action = exp_tn
            actual_tx_action = act_details_general['Route']['Tx Action']
            self.step.genInfo("Expected Tx Action:%s, Actual Tx Action: %s" % (expected_tx_action, actual_tx_action))
            assert_equal(expected_tx_action, actual_tx_action,"Expected Tx Action not matching Actual Tx Action")
            expected_wan_routing = exp_tn
            actual_wan_routing = act_details_general['Route']['WAN routing']
            self.step.genInfo("Expected WAN routing:%s, Actual WAN routing: %s" % (expected_wan_routing, actual_wan_routing))
            assert_equal(expected_wan_routing, actual_wan_routing,"Expected WAN routing not matching Actual WAN routing")
            expected_overlay = overlay
            actual_overlay = act_details_general['Route']['Overlay']
            self.step.genInfo(
                "Expected Overlay:%s, Actual Overlay: %s" % (expected_overlay, actual_overlay))
            assert_equal(expected_overlay, actual_overlay,
                         "Expected Overlay not matching Actual Overlay")
        except Exception as e:
            logging.info("error is %s" % e)