import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.Test_NextHop200,
    pytest.mark.test_07_verify_next_hop_table_after_reboot_dut,
    pytest.mark.skip()
]
class test07VerifyNextHopTableAfterRebootDut(systemVxoaSpirent200NextHopTemp, TestCase):
    """
        Feature: 200 next Hop
        =======

        Testcase: TC07 | Reboot the DUT and check the next hop table from CLI.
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
        7. Reboot Appliance ECV-A [DUT]
        8. Verify "Show l3 nexthop" & "show subnet" tables on ECV-A

        support: <redacted-ip>+
        author: Pavan
    """
    def init(self):
        self.step.genStep(" Insifde Init of test 07 file ")

    def test_07_Verify_Next_Hop_Table_After_Reboot_Dut(self):
        self.spirentConfiguration()
        self.step.genInfo(" Wait for  30  seconds for Spirent configuration to Settle")
        time.sleep(30)

        self.step.genStep("Verify 200 Next Hop on the Appliance %s" %self.spsessions[0].hostname)
        self.verify200NextHop(count=200)
        self.step.genStep("Verify 200 subnet on the Appliance %s" %self.spsessions[0].hostname)
        self.verify200subnet(count=200)

        total_nentries_bfr = self.total_next_hop[0]
        self.step.genStep("Total nentries before reboot: %s " %total_nentries_bfr)

        self.step.genStep("Reboot Appliance DUT %s" %self.spsessions[0].hostname)
        self.rebootAppliances(self.spsessions[0])

        self.step.genStep("Wait 180s till BGP is established")
        time.sleep(240)
         #put try catch block and check in for loop for status every 1 minute
        self.step.genStep("Verify 200 Next Hop on the Appliance after Reboot %s" %self.spsessions[0].hostname)
        self.verify200NextHop(count=200)
        self.step.genStep("Verify 200 subnet on the Appliance after Reboot %s" %self.spsessions[0].hostname)
        self.verify200subnet(count=200)

        total_nentries_after = self.total_next_hop[0]
        self.step.genStep("Total nentries after reboot : %s " % total_nentries_after)

        assert_equal(total_nentries_bfr,total_nentries_after)

    def tearDown(self):
        try:
            self.step.genStep("teardown: In TC:07 ")
            if self.stc_flag:
                self.step.genStep("teardown: Disconnecting Spirent")
                self.disconnectSpirent()
        except Exception as e:
            self.step.genWarning("Exception in teardown In TC:07:  %s" % e)
        finally:
            self.step.genStep('****** Tear Down  Complete  In TC:07!!! ******')

