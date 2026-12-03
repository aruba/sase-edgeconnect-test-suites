import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.Test_NextHop200,
    pytest.mark.test_09_verify_next_hop_when_tunnel_down
]
class test09VerifyNextHopWhenTunnelDown(systemVxoaSpirent200NextHopTemp, TestCase):
    """
        Feature: 200 next Hop
        =======

        Testcase: TC09 | Tunnel down with EC site and verify the next hop table.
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
        7. Bring down tunnel on Appliance ECV-A [DUT]
        8. Verify "Show l3 nexthop" & "show subnet" tables on ECV-A
        9. Bring up tunnel back on Appliance ECV-A [DUT]
        10. Verify "Show l3 nexthop" & "show subnet" tables on ECV-A

        support: <redacted-ip>+
        author: Pavan
    """
    def init(self):
        self.step.genStep(" Insifde Init of test 09 file ")

    def test_09_verify_next_hop_when_tunnel_down(self):

        self.spirentConfiguration()
        self.step.genInfo(" Wait for  30  seconds for Spirent configuration to Settle")
        time.sleep(30)

        self.step.genStep("Verify 200 Next Hop on the Appliance %s" % self.spsessions[0].hostname)
        self.verify200NextHop(count=200)
        self.step.genStep("Verify 200 subnet on the Appliance %s" % self.spsessions[0].hostname)
        self.verify200subnet(count=200)

        total_nentries_bfr = self.total_next_hop[0]
        self.step.genStep("Total nentries before Tunnel flap: %s " % total_nentries_bfr)

        self.step.genStep("Bring down tunnel  %s  on Appliance DUT : %s" % (self.tunnel_name[0], self.spsessions[0].hostname))
        self.tunnel_down(self.sps[0], self.tunnel_name[0])
        time.sleep(120)

        self.step.genStep("Verify 200 Next Hop on the Appliance %s when Tunnel is Down " % self.spsessions[0].hostname)
        self.verify200NextHop(count=200)
        self.step.genStep("Verify 200 subnet on the Appliance %s when Tunnel is Down " % self.spsessions[0].hostname)
        self.verify200subnet(count=200)

        self.step.genStep("Bring up Tunnel %s  on Appliance DUT : %s" % (self.tunnel_name[0], self.spsessions[0].hostname))
        self.tunnel_up(self.sps[0], self.tunnel_name[0])

        self.step.genStep("Wait 120s")
        time.sleep(120)

        self.step.genStep("Verify 200 Next Hop on the Appliance %s after Tunnel is bought up " % self.spsessions[0].hostname)
        self.verify200NextHop(count=200)
        self.step.genStep("Verify 200 subnet on the Appliance %s after Tunnel is bought up " % self.spsessions[0].hostname)
        self.verify200subnet(count=200)

        total_nentries_after = self.total_next_hop[0]
        self.step.genStep("Total nentries after Tunnel flap : %s " % total_nentries_after)

        assert_equal(total_nentries_bfr,total_nentries_after)

    def tearDown(self):
        try:
            self.step.genStep("teardown: In TC:09 ")
            if self.stc_flag:
                self.step.genStep("teardown: Disconnecting Spirent")
                self.disconnectSpirent()
        except Exception as e:
            self.step.genWarning("Exception in teardown In TC:09:  %s" % e)
        finally:
            self.step.genStep('****** Tear Down  Complete  In TC:09!!! ******')
