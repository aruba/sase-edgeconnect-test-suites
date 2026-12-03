import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.Test_NextHop200,
    pytest.mark.test_02_Verify_Ping_To_Other_Appliances
]
class test02VerifyPingToOtherAppliances(systemVxoaSpirent200NextHopTemp, TestCase):
    """
        Feature: 200 next Hop
        =======

        Testcase: TC02 | Initiate traffic to Other EC appliances and check the reachability status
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
        6. Verify ping to ecva ,ecvb and bgp Neighbor

        support: <redacted-ip>+
        author: Pavan
    """

    def init(self):
        self.step.genStep(" Insifde Init of test 02 file ")

    def test_02_Verify_Ping_To_Other_Appliances(self):
        self.spirentConfiguration()
        self.step.genInfo(" Wait for  30  seconds for Spirent configuration to Settle")
        time.sleep(30)
        self.dst_ip = [self.tb_params['SP2_APPIP'], self.tb_params['SP3_APPIP'], self.drive_data['bgp_neigh_ip'][0]]
        for j in range(len(self.dst_ip)):
            self.step.genStep("Ping from %s to %s" % (self.spsessions[0].hostname, self.dst_ip[j]))
            for i in range(10):
                self.step.genInfo("Loop : %s" % i)
                output = self.initiate_ping(self.spsessions[0], self.dst_ip[j])
                loss_percent = self.getPingPercent(output)
                if int(loss_percent) == 0:
                    self.verifyFlow1(self.tb_params['SP1_APPIP'], self.dst_ip[j], port1=0, port2=0, sp=self.sps[0],
                                     appExp='Icmp')
                    break
                if i == 9:
                    flag = False
                    assert flag, "Ping Failed to neighbor appliances"

    def tearDown(self):
        try:
            self.step.genStep("teardown: In TC:02 ")
            if self.stc_flag:
                self.step.genStep("teardown: Disconnecting Spirent")
                self.disconnectSpirent()
        except Exception as e:
            self.step.genWarning("Exception in teardown In TC:02:  %s" % e)
        finally:
            self.step.genStep('****** Tear Down  Complete  In TC:02!!! ******')