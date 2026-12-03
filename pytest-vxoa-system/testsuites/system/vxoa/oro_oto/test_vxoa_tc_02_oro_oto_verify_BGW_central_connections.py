import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.test_vxoa_tc_02_oro_oto_verify_BGW_central_connections,
    pytest.mark.oro_oto_mini_reg
]
class testVxoaTc02OroOtoVerifyBgwCentralConnections(SystemVxoaOroOtoTemp,TestCase):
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


    Testcase: verify aruba central connections and oro/oto connections on EC &  BGW

    Test steps:
                1. Verify  aruba central details on the Aruba Branch Gateway
                2. Verify  aruba central control-channel details on the Aruba Branch Gateway
                3. Verify  maximum supported routes on the Aruba Branch Gateway


    Supported VXOA version: 9.5
    Feature:                oro, oto
    Keyword:                oro, oto
    Category/Group:         oro_oto
    """

    def init(self):
        self.step.genStep("In testcase init")
        self.custom_prompt = r'\(\S+\) \*?\#'
        self.vrs = createAllVRInfo()

    def test_vxoa_tc_02_oro_oto_verify_BGW_central_connections(self):
        self.step.genStep("Verify Aruba BGW central connections")
        for bgw in [self.vrs[6],self.vrs[7]]:
            bgw_Aruba_Central_details = self.verifyArubaCentralDetails(bgw)
            assert_equal(self.aruba_central_details[0],bgw_Aruba_Central_details[0])

            bgw_Aruba_Central_Control_details = self.verifyArubaCentralControlDetails(bgw)
            assert_equal(self.aruba_central_details[1],bgw_Aruba_Central_Control_details[0])

    def tearDown(self):
        self.step.genStep("TC 2 : Testcase TearDown")
