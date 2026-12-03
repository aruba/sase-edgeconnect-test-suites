import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.Test_NextHop200,
    pytest.mark.test_08_verify_next_hop_with_interface_wan0_flap,
    pytest.mark.skip()
]
class test08VerifyNextHopWithInterfaceWan0Flap(systemVxoaSpirent200NextHopTemp, TestCase):
    """
        Feature: 200 next Hop
        =======

        Testcase: TC08 | Disable the interface on the DUT and verify the next hop table [VXOA-62425]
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
        7. Disable wan0 interface on Appliance ECV-A [DUT]
        8. Verify "Show l3 nexthop" & "show subnet" tables on ECV-A
        9. Enable wan0 interface on Appliance ECV-A [DUT]
        10. Verify "Show l3 nexthop" & "show subnet" tables on ECV-A

        support: <redacted-ip>+
        author: Pavan
    """
    def init(self):
        self.step.genStep(" Insifde Init of test 08 file ")

    def test_08_verify_next_hop_with_interface_wan0_flap(self):
        self.spirentConfiguration()
        self.step.genInfo(" Wait for  30  seconds for Spirent configuration to Settle")
        time.sleep(30)

        self.step.genStep("Verify 200 Next Hop on the Appliance %s" %self.spsessions[0].hostname)
        self.verify200NextHop(count=200)
        self.step.genStep("Verify 200 subnet on the Appliance %s" %self.spsessions[0].hostname)
        self.verify200subnet(count=200)

        total_nentries_bfr = self.total_next_hop[0]
        self.step.genStep("Total nentries before interface flap: %s " %total_nentries_bfr)

        self.step.genStep("Bring interface  %s down on Appliance DUT : %s" %(self.drive_data['intf'][0], self.spsessions[0].hostname))
        self.flap_sp_interface(self.spsessions[0], self.drive_data['intf'][0])
        time.sleep(120)

        self.step.genStep("Verify 200 Next Hop on the Appliance %s when interface is Down " %self.spsessions[0].hostname)
        self.verify200NextHop(count=3)
        self.step.genStep("Verify 200 subnet on the Appliance %s when interface is Down " %self.spsessions[0].hostname)
        self.verify200subnet(count=0)

        self.step.genStep("Bring up interface %s  on Appliance DUT : %s" %(self.drive_data['intf'][0], self.spsessions[0].hostname))
        self.flap_sp_interface(self.spsessions[0], self.drive_data['intf'][0], state="enable")

        self.step.genStep("Wait 240s till BGP is established")
        time.sleep(240)

        self.step.genStep("Verify 200 Next Hop on the Appliance %s after Interface is bought up " %self.spsessions[0].hostname)
        self.verify200NextHop(count=200)
        self.step.genStep("Verify 200 subnet on the Appliance %s after Interface is bought up " %self.spsessions[0].hostname)
        self.verify200subnet(count=200)

        total_nentries_after = self.total_next_hop[0]
        self.step.genStep("Total nentries after interface flap : %s " % total_nentries_after)

        assert_equal(total_nentries_bfr,total_nentries_after)

    def tearDown(self):
        try:
            self.step.genStep("teardown: In TC:08 ")
            if self.stc_flag:
                self.step.genStep("teardown: Disconnecting Spirent")
                self.disconnectSpirent()
        except Exception as e:
            self.step.genWarning("Exception in teardown In TC:08:  %s" % e)
        finally:
            self.step.genStep('****** Tear Down  Complete  In TC:08!!! ******')
