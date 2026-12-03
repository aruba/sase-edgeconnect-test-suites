import pytest

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_bgp_vrf_temp import SystemVxoaBGPvrf


pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.test_vxoa_tc_14_oro_oto_verify_OAP_Static_routes_BGW_to_EC
]
class testVxoaTc14OroOtoVerifyOAPStaticRoutesBGWtoEC(SystemVxoaOroOtoTemp, SystemVxoaOspfVrf, SystemVxoaBGPvrf, TestCase):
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


    Testcase:
    Test steps:
                1. Go to Admin distance page in UI & Orch, and verify all new types (OAP route types) of Admin distance is listed/shown.
                2.Ensure BGP peers are in ESTABLISHED state in hub EC in "default"; verify peers comes up and exchange routes (regression)


    Supported VXOA version: 9.5
    Feature:                oro, oto
    Keyword:                oro, oto
    Category/Group:         oro_oto
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("In testcase init")
        self.system_ip_ecxs1 = \
            getGmsRestSession(GmsRestURL.APPLIANCE_LOOPBACK % self.nepk_dict[self.sps[1]['name']])['lo20000']['ipaddr']
        self.system_ip_ecm = \
            getGmsRestSession(GmsRestURL.APPLIANCE_LOOPBACK % self.nepk_dict[self.sps[0]['name']])['lo20000']['ipaddr']
        # self.custom_prompt = r'\(\S+\) \*?\#'
        self.custom_prompt = r"\(SQA\-(AUTO|Auto)15\-BGW\d+\) \#"
        self.vrs = createAllVRInfo()
        self.exp_oap_routes = 3

    def test_vxoa_tc_14_oro_oto_verify_OAP_Static_routes_BGW_to_EC(self):

        self.step.genStep("Verify  OAP Routes on ECs, OAP-STATIC routes should have been Learnt through ORO on ECs")
        self.step.genInfo("\n\n\t\t  BGW- ----> ORO -----> [OAP-STATIC] EC \n")
        self.step.genInfo("=============================================================")
        for prefix1,prefix2 in zip(self.bgw1_prefix[:3],self.bgw2_prefix[:3]):
            self.verify_subnet(self.sps[0], prefix1, route_type='oap_static')
            self.verify_subnet(self.sps[1], prefix1, route_type='oap_static')
            self.verify_subnet(self.sps[0], prefix2, route_type='oap_static')
            self.verify_subnet(self.sps[1], prefix2, route_type='oap_static')

    def tearDown(self):
        self.step.genStep("TC 14 : Testcase TearDown")
