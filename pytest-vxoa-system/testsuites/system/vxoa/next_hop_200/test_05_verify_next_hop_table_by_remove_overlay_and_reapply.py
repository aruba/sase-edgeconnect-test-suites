import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.Test_NextHop200,
    pytest.mark.test_05_verify_next_hop_table_by_remove_overlay_and_reapply
]
class test05VerifyNextHopTableByRemoveOverlayAndReapply(systemVxoaSpirent200NextHopTemp, TestCase):
    """
        Feature: 200 next Hop
        =======

        Testcase: TC05 | Remove the overlays for other EC applainces and verify the table
        ---------

        Topology:
        ---------
                                              VPLS Configured
                                            -------------------
        Spirent STC v3 --------------------|VR1-------------VR2|---------------- Spirent STC v2
        BGP Routes                         --------------------                 200 Next hop devices Emulated
        generated &                          |             |
        Injected                             |             |
                                             |             |
                                        ECVA-A[DUT]        ECV-B

        Steps :
        --------
        1. Connect to Spirent Chassis and reserve the ports
        2. Create BGP neighbour device on Spirent v2
        3. Inject BGP routes from Spirent v2
        4. Create 200 next hop devices on Spirent V3
        5. Resolve Arp and Start all the devices
        6. Verify "Show l3 nexthop" & "show subnet" tables on ECV-A
        7. Remove overlay on the Orchestrator
        8. Verify "Show l3 nexthop" & "show subnet" tables on ECV-A
        9. Re-Apply overlay on the Orchestrator
        10.Verify "Show l3 nexthop" & "show subnet" tables on ECV-A


        support: <redacted-ip>+
        author: Pavan
    """

    def init(self):
        self.step.genStep(" Insifde Init of test 05 file ")

    def test_05_Verify_Next_Hop_Table_By_Remove_Overlay_And_Reapply(self):
        self.spirentConfiguration()
        self.step.genInfo(" Wait for  30  seconds for Spirent configuration to Settle")
        time.sleep(30)

        self.step.genStep("Verify 200 Next Hop on the Appliance %s" %self.spsessions[0].hostname)
        self.verify200NextHop(count=200)
        self.step.genStep("Verify 200 subnet on the Appliance %s" %self.spsessions[0].hostname)
        self.verify200subnet(count=200)

        total_nentries_bfr = self.total_next_hop[0]
        self.step.genStep("Total nentries with overlay: %s " % total_nentries_bfr)

        self.step.genStep("Remove overlay on the Orchestrator")
        self.gmsrest.removeApplyOverlay()
        time.sleep(120)

        self.step.genStep("Verify 200 Next Hop on the Appliance %s after removing overlay " %self.spsessions[0].hostname)
        self.verify200NextHop(count=200)
        self.step.genStep("Verify 200 subnet on the Appliance %s after removing overlay " %self.spsessions[0].hostname)
        self.verify200subnet(count=200)

        total_nentries_after = self.total_next_hop[0]
        self.step.genStep("Total nentries wihtout overlay  : %s " % total_nentries_after)

        self.step.genStep("Re-apply overlay on the Orchestrator")
        overlay_id = self.get_overlay_id(self.drive_data['overlay_name'][0])
        self.applyOverlay(overlay_id)
        time.sleep(300)

        assert_equal(total_nentries_bfr,total_nentries_after)

        self.step.genStep("Verify 200 Next Hop on the Appliance %s after re-applying overlay " %self.spsessions[0].hostname)
        self.verify200NextHop(count=200)
        self.step.genStep("Verify 200 subnet on the Appliance %s after re-applying overlay " %self.spsessions[0].hostname)
        self.verify200subnet(count=200)

        total_nentries_after = self.total_next_hop[0]
        self.step.genStep("Total nentries with overlay again  : %s " % total_nentries_after)

        assert_equal(total_nentries_bfr,total_nentries_after)

    def tearDown(self):
        try:
            self.step.genStep("teardown: In TC:05 ")
            if self.stc_flag:
                self.step.genStep("teardown: Disconnecting Spirent")
                self.disconnectSpirent()
        except Exception as e:
            self.step.genWarning("Exception in teardown In TC:05:  %s" % e)
        finally:
            self.step.genStep('****** Tear Down  Complete  In TC:05!!! ******')