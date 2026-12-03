import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.Test_NextHop200,
    pytest.mark.test_04_verify_next_hop_after_BGP_neigbourship_bounce
]
class test04VerifyNextHopAfterBGPNeigbourshipBounce(systemVxoaSpirent200NextHopTemp, TestCase):
    """
        Feature: 200 next Hop
        =======

        Testcase: TC04 | Bring down BGP neighbourship and again bring up the neighbourship and verify the table.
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
        7. Bring down BGP by disabling BGP config on Orchestrator
        8. Verify "Show l3 nexthop" & "show subnet" tables on ECV-A
        9. Bring Up BGP by disabling BGP config on Orchestrator
        10.Verify "Show l3 nexthop" & "show subnet" tables on ECV-A


        support: <redacted-ip>+
        author: Pavan
    """

    def init(self):
        self.step.genStep(" Insifde Init of test 04 file ")

    def test_04_Verify_Next_Hop_After_BGP_Neigbourship_Bounce(self):
        self.spirentConfiguration()
        self.step.genInfo(" Wait for  30  seconds for Spirent configuration to Settle")
        time.sleep(30)

        self.step.genStep("Verify 200 Next Hop on the Appliance %s" %self.spsessions[0].hostname)
        self.verify200NextHop(count=200)
        self.step.genStep("Verify 200 subnet on the Appliance %s" %self.spsessions[0].hostname)
        self.verify200subnet(count=200)

        self.step.genStep("Bring Down BGP Neighbours on Orchestrator")
        self.step.genStep("Delete BGP NEIGHBOR ")
        self.deleteBGPNeighbor()
        self.step.genStep("Disable BGP Config ")
        self.disableBGPCOnfig()
        time.sleep(180)
        self.step.genStep("Verify  Next Hop on the Appliance %s to be default " %self.spsessions[0].hostname)
        self.verify200NextHop(count=3)
        self.step.genStep("Verify  subnet on the Appliance %s to be default" %self.spsessions[0].hostname)
        self.verify200subnet(count=0)

        self.step.genStep("Restore  BGP Neighbours on Orchestrator")
        self.step.genStep("Configure Global BGP on the Appliance ")
        self.configBGP()
        self.step.genStep("Configure BGP Neighbor on the Appliance ")
        self.addBGPNeighbor()

        self.step.genStep("Wait 180s till BGP is established")
        time.sleep(180)

        self.step.genStep("Verify 200 Next Hop on the Appliance %s" %self.spsessions[0].hostname)
        self.verify200NextHop(count=200)
        self.step.genStep("Verify 200 subnet on the Appliance %s" %self.spsessions[0].hostname)
        self.verify200subnet(count=200)

    def tearDown(self):
        try:
            self.step.genStep("teardown: In TC:04 ")
            if self.stc_flag:
                self.step.genStep("teardown: Disconnecting Spirent")
                self.disconnectSpirent()
        except Exception as e:
            self.step.genWarning("Exception in teardown In TC:04:  %s" % e)
        finally:
            self.step.genStep('****** Tear Down  Complete  In TC:04!!! ******')