import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.test_vxoa_tc_01_oro_oto_verify_EC_central_connections,
    pytest.mark.oro_oto_mini_reg
]
class testVxoaTc01OroOtoVerifyEcCentralConnections(SystemVxoaOroOtoTemp,TestCase):
    """
    Automation of ORO/OTO feature using CLI show command based verifications and validations
    author:     Pavan

    Topology:
     _________

                                               +-----------------------------------------------------------------------------------------+
 +-------+            +--------+               |                               +----------------------------------------------+          |            +----------+         +---------+
 | VR1   +----OSPF ---+ ECXS1  +----------------                               |       ARUBA CENTRAL Instance on Workspace    |          +------------|  Aruba   +---OSPF--+  VR5    |
 +-------+            +--------+               |                               +----------------------------------------------+          |            |  BGW-1   |         |         |
                                               |                                                                                         |            +----------+         +---------+
                                               |                                         +-----------------------------+                 |
                                               |  +---------------------+                |            OTO              |                 |
                                               |  |   ORCHESTRATOR      |                |                             |                 |
                                               |  |                     |                +-----------------------------+                 |
                                               |  +---------------------+                                                                |
+--------+            +--------+               |                                         +------------------------------+                |
|  VR4   +---BGP------+  ECM   +---------------|                                         |                              |                |           +------------+          +---------+
+--------+            +--------+               |                                         |             ORO              |                +-----------| Aruba BGW-2+---BGP----+  VR6    |
                                               |                                         +------------------------------+                |           +------------+          +---------+
                                               |                                                                                         |
                                               +-----------------------------------------------------------------------------------------+


    Testcase: verify arubal central connections and oro/oto connections on EC &  BGW

    Test steps:
                1. Verify  aruba central websocket connection details on ECVs
                2. Verify  aruba central OTO gRPC connection status
                3. Verify  aruba central ORO gRPC connection status

    Supported VXOA version: 9.5
    Feature:                oro, oto
    Keyword:                oro, oto
    Category/Group:         oro_oto
    """

    def init(self):
        self.step.genStep("In testcase init")

    def test_vxoa_tc_01_oro_oto_verify_EC_central_connections(self):
        self.step.genStep("Verify OTO and ORO central connections on ECs")
        for sp in [self.sps[0],self.sps[1]]:
            result = applianceGetBySp(RestURL.SPPORTAL_STATUS ,sp)
            for key, value in result.items():
                if key == 'centralWsReach':
                    self.step.genStep("Verifying Aruba central connections status on EC for %s : \n" %key)
                    # aruba_central_details
                    self.step.genInfo(f"\n---------------------------------------------------------------------------------------------------------------------------------------\n"
                                      f" Variable | Expected values \n "
                                      f" enabled: True \n"
                                      f" Central Host:  {self.aruba_central_details[0]} \n" 
                                      f" Connection Status:  True \n"
                                      f"---------------------------------------------------------------------------------------------------------------------------------------\n")
                    assert_true(value['enabled'], "Aruba central connection is not enabled on EC , expected enabled status is True")
                    assert_equal(
                        list(value['state']['all'].keys())[0],
                        self.aruba_central_details[0],
                        "Aruba central host name mismatch on EC , expected host name is %s" % self.aruba_central_details[0] )
                    assert_true(value['state']['all'][self.aruba_central_details[0]]['1']['connected'],
                                " Aruba central connection status is not connected on EC , expected connection status is True")

                elif key == 'oroGrpcReach':
                    self.step.genStep("Verifying Aruba central ORO gRPC connection status on EC for %s :\n" %key)
                    self.step.genInfo(f"\n--------------------------------------------------------------------------------------------------------------------------------------\n"
                                      f" Variable | Expected values \n "
                                      f" enabled: True \n"
                                      f" Connection Status:  True \n"
                                      f"---------------------------------------------------------------------------------------------------------------------------------------\n")
                    assert_true(value['enabled']," Aruba central ORO gRPC connection is not enabled on EC , expected enabled status is True")
                    assert_true(value['state']['data']['1']['connected']," Aruba central ORO gRPC connection status is not connected on EC , expected connection status is True")
                elif key == 'otoGrpcReach':
                    self.step.genStep("Verifying Aruba central OTO gRPC connection status on EC for %s : \n" %key)
                    self.step.genInfo(f"\n--------------------------------------------------------------------------------------------------------------------------------------\n"
                                        f" Variable | Expected values \n "
                                        f" enabled:  True \n"
                                        f" Connection Status: True \n"
                                        f"---------------------------------------------------------------------------------------------------------------------------------------\n")
                    assert_true(value['enabled']," Aruba central OTO gRPC connection is not enabled on EC , expected enabled status is True")
                    assert_true(value['state']['data']['1']['connected']," Aruba central OTO gRPC connection status is not connected on EC , expected connection status is True")
                elif key == 'centralHostname':
                    self.step.genStep("Verifying Aruba central host connection status on EC for %s : \n" %key)
                    self.step.genInfo(f"\n--------------------------------------------------------------------------------------------------------------------------------------\n"
                                      f" Variable | Expected values "
                                      f" Central Host:  {self.aruba_central_details[0]} \n"
                                      f"---------------------------------------------------------------------------------------------------------------------------------------\n")
                    assert_equal(value, self.aruba_central_details[0]," Aruba central host name mismatch on EC , expected host name is %s" % self.aruba_central_details[0])

    def tearDown(self):
        self.step.genStep("TC 1: Testcase TearDown")
