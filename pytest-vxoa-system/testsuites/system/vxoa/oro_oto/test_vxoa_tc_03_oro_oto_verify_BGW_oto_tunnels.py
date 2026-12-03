import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.test_vxoa_tc_03_oro_oto_verify_BGW_oto_tunnels,
    pytest.mark.oro_oto_mini_reg
]
class testVxoaTc03OroOtoVerifyBgwOtoTunnels(SystemVxoaOroOtoTemp,TestCase):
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


    Testcase: verify OAP OTO tunnels on BGW

    Test steps:
                1. verify OAP OTO tunnels on BGW
                2. Verify  show ip oap tunnel command and status of oto tunnels

    Supported VXOA version: 9.5
    Feature:                oro, oto
    Keyword:                oro, oto
    Category/Group:         oro_oto

    """
    def init(self):
        self.step.genStep("In testcase init")
        self.custom_prompt = r'\(\S+\) \*?\#'
        self.vrs = createAllVRInfo()

    def test_vxoa_tc_03_oro_oto_verify_BGW_oto_tunnels(self):
        self.step.genStep("Verify Aruba BGW oto tunnels")
        for bgw in [self.vrs[6],self.vrs[7]]:
            self.verifyOAPConnectionOnBGW(bgw)
            self.verifyOAPTunnelsOnBGW(bgw)

    def tearDown(self):
        self.step.genStep("TC 3 : Testcase TearDown")
        