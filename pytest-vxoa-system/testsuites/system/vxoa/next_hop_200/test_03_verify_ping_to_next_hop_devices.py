import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.Test_NextHop200,
    pytest.mark.test_03_Verify_Ping_To_Next_Hop_Devices
]
class test03VerifyPingToNextHopDevices(systemVxoaSpirent200NextHopTemp, TestCase):
    """
        Feature: 200 next Hop
        =======

        Testcase: TC03 | Send traffic for configured next hops and verify the connectivity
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
        6. Ping to random Next Hop IP addresses from ECV-A[DUT]

        support: <redacted-ip>+
        author: Pavan
    """

    def init(self):
        self.step.genStep(" Insifde Init of test 03 file ")

    def test_03_Verify_Ping_To_Next_Hop_Devices(self):
        self.spirentConfiguration()
        self.step.genInfo(" Wait for  30  seconds for Spirent configuration to Settle")
        time.sleep(30)
        for i in range(10):
            randint = random.randrange(15,214)
            self.step.genStep("Ping to  Random 10 nexthop  Devices | Iteration:%s Source: %s Random Next Hop IP:%s " % ( i,self.spsessions[0].hostname, self.drive_data['nh_subnet'][0]+str(randint)))
            for j in range(10):
                self.step.genInfo("Loop : %s" % j)
                output = self.initiate_ping(self.spsessions[0], self.drive_data['nh_subnet'][0]+str(randint))
                loss_percent = self.getPingPercent(output)
                if int(loss_percent) == 0:
                    self.verifyFlow1(self.tb_params['SP1_APPIP'], self.drive_data['nh_subnet'][0]+str(randint), port1=0, port2=0, sp=self.sps[0], appExp='Icmp')
                    break
                if i == 9:
                    flag = False
                    assert flag, "Ping Failed to random Next hop appliances"

    def tearDown(self):
        try:
            self.step.genStep("teardown: In TC:03 ")
            if self.stc_flag:
                self.step.genStep("teardown: Disconnecting Spirent")
                self.disconnectSpirent()
        except Exception as e:
            self.step.genWarning("Exception in teardown In TC:03:  %s" % e)
        finally:
            self.step.genStep('****** Tear Down  Complete  In TC:03!!! ******')