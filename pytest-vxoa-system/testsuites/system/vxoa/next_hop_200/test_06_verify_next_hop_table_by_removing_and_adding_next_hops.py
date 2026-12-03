import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.Test_NextHop200,
    pytest.mark.test_06_verify_next_hop_table_by_removing_and_adding_next_hops
]
class test06VerifyNextHopTableByRemovingAndAddingNextHops(systemVxoaSpirent200NextHopTemp, TestCase):
    """
        Feature: 200 next Hop
        =======

        Testcase: TC06 | Delete next hop and re-add it and check the table and connectivity.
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
        7. Disconnect the spirent and hence remove the Next hops from table
        8. Verify "Show l3 nexthop" & "show subnet" tables on ECV-A
        9. Re-connect the spirent
        10.Verify "Show l3 nexthop" & "show subnet" tables on ECV-A


        support: <redacted-ip>+
        author: Pavan
    """

    def init(self):
        self.step.genStep(" Insifde Init of test 06 file ")

    def test_06_Verify_Next_Hop_Table_By_Removing_And_Adding_Next_Hops(self):
        self.spirentConfiguration()
        self.step.genInfo(" Wait for  30  seconds for Spirent configuration to Settle")
        time.sleep(30)

        self.step.genStep("Verify 200 Next Hop on the Appliance %s" %self.spsessions[0].hostname)
        self.verify200NextHop(count=200)
        self.step.genStep("Verify 200 subnet on the Appliance %s" %self.spsessions[0].hostname)
        self.verify200subnet(count=200)

        total_nentries_bfr = self.total_next_hop[0]
        self.step.genStep("Total nentries with overlay: %s " % total_nentries_bfr)

        self.step.genStep("Remove Next Hops on spirent")
        self.disconnectSpirent()
        time.sleep(60)

        self.step.genStep("Verify  Next Hop on the Appliance %s to be default " %self.spsessions[0].hostname)
        self.verify200NextHop(count=3)
        self.step.genStep("Verify  subnet on the Appliance %s to be default" %self.spsessions[0].hostname)
        self.verify200subnet(count=0)

        self.step.genStep("Bring up next Hops on spirent by reconnecting ")
        self.spirentConfiguration()
        self.step.genInfo(" Wait for  30  seconds for Spirent configuration to Settle")
        time.sleep(60)

        self.step.genStep("Verify 200 Next Hop on the Appliance %s after reconnecting " %self.spsessions[0].hostname)
        self.verify200NextHop(count=200)
        self.step.genStep("Verify 200 subnet on the Appliance %s after reconnecting " %self.spsessions[0].hostname)
        self.verify200subnet(count=200)

        total_nentries_after = self.total_next_hop[0]
        self.step.genStep("Total nentries after : %s " % total_nentries_after)

        assert_equal(total_nentries_bfr,total_nentries_after)

    def tearDown(self):
        try:
            self.step.genStep("teardown: In TC:06 ")
            if self.stc_flag:
                self.step.genStep("teardown: Disconnecting Spirent")
                self.disconnectSpirent()
        except Exception as e:
            self.step.genWarning("Exception in teardown In TC:06:  %s" % e)
        finally:
            self.step.genStep('****** Tear Down  Complete  In TC:06!!! ******')