import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.Test_NextHop200,
    pytest.mark.test_01_Verify_L3_NextHop_and_Subnet_Table
]
class test01VerifyL3NextHopandSubnetTable(systemVxoaSpirent200NextHopTemp, TestCase):
    """
        Feature: 200 next Hop
        =======

        Testcase: TC01 | Configure 200 next hops on SP2 and verify the next hop table using show l3 nexthops on DUT.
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
        6. Verify show l3 nexthop table
        7. Verify Show subnet table

        support: <redacted-ip>+
        author: Pavan
    """

    def init(self):
        self.step.genStep(" Insifde Init of test 01 file ")

    def test_01_Verify_L3_NextHop_and_Subnet_Table(self):
        self.spirentConfiguration()
        self.step.genInfo(" Wait for  30  seconds for Spirent configuration to Settle")
        time.sleep(80)
        self.step.genStep("Verify 200 Next Hop on the Appliance %s" %self.spsessions[0].hostname)
        self.verify200NextHop(count=200)
        self.step.genStep("Verify 200 subnet on the Appliance %s" %self.spsessions[0].hostname)
        self.verify200subnet(count=200)

    def tearDown(self):
        try:
            self.step.genStep("teardown: In TC:01 ")
            if self.stc_flag:
                self.step.genStep("teardown: Disconnecting Spirent")
                self.disconnectSpirent()
        except Exception as e:
            self.step.genWarning("Exception in teardown In TC:01:  %s" % e)
        finally:
            self.step.genStep('****** Tear Down  Complete  In TC:01!!! ******')

