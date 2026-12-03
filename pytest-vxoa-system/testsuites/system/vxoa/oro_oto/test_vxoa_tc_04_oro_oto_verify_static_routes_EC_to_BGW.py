import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.test_vxoa_tc_04_oro_oto_verify_static_routes_EC_to_BGW,
    pytest.mark.oro_oto_mini_reg
]
class testVxoaTc04OroOtoVerifyStaticRoutesEcToBgw(SystemVxoaOroOtoTemp,TestCase):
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


    Testcase: Verify EC forwards all types of routes only in "default" to Central/oro
             Verify EC forwards all local static, connected and loopback subnets to ORO

    Test steps:
                1.Configure Static prefix routes on  hubs ( ECSX1 and ECM )
                2.Verify that Static routes are shared to ORO  from hub ECs
                3.Verify that OAP-STATIC routes are learnt through ORO on BGW1 and BGW2
                4.Verify using the "show ip oap route " command for presence of static routes prefixes configured on step 1


    Supported VXOA version: 9.5
    Feature:                oro, oto
    Keyword:                oro, oto
    Category/Group:         oro_oto

    """
    def init(self):
        self.step.genStep("In testcase init")
        self.custom_prompt = r'\(\S+\) \*?\#'
        self.vrs = createAllVRInfo()
        self.ip_subnet_list = self.ecxs1_hub1_prefix + self.ecm_hub2_prefix
        self.exp_oap_routes = 6

    def test_vxoa_tc_04_oro_oto_verify_static_routes_EC_to_BGW(self):
        self.step.genStep("Create Static routes on ECs")
        for sp,prefix in zip([self.sps[0],self.sps[1]],[self.ecxs1_hub1_prefix ,self.ecm_hub2_prefix]):
            self.addStaticRoutesOnSp(sp, prefixes=prefix)

        self.step.genStep("Verify OAP Static Routes on BGWs, OAP routes should have Learnt through ORO ")
        self.step.genInfo("\n\n\t\t EC ----> ORO -----> [OAP-STATIC] BGW \n")
        self.step.genInfo("=========================================================")
        for bgw in [self.vrs[6], self.vrs[7]]:
            self.verifyOAPRoutesOnBGW(bgw, subnet_list=self.ip_subnet_list, route_type='static', mac=self.hubs_mac,exp_routes=6)

    def tearDown(self):
        self.step.genStep("TC 4 : Testcase TearDown")

        for sp,prefix in zip([self.sps[0],self.sps[1]],[self.ecxs1_hub1_prefix ,self.ecm_hub2_prefix]):
            self.removeStaticRoutesOnSp(sp, prefixes=prefix)
        time.sleep(60)

