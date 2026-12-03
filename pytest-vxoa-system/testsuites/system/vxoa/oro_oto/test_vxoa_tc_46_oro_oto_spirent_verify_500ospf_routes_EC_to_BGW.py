import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import ipaddress

pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.oro_oto_spirent,
    pytest.mark.test_vxoa_tc_46_oro_oto_spirent_verify_500ospf_routes_EC_to_BGW
]
class testVxoaTc46OroOtospirentVerify500OSPFRoutesEcToBgw(SystemVxoaOroOtoTemp,TestCase):
    """

    Automation of ORO/OTO feature,sprirent related 500 OSPF routes verification.
    author:     ddaneswari

    Topology:
     _________

                                               +-----------------------------------------------------------------------------------------+
 +-------+            +--------+               |                               +----------------------------------------------+          |            +----------+         +---------+
 | VR1   +----OSPF ---+ ECXS1  +---------------|                               |       ARUBA CENTRAL Instance on Workspace    |          +------------|  Aruba   +---OSPF--+  VR5    |
 +-------+            +--------+               |                               +----------------------------------------------+          |            |  BGW-1   |         |         |
                           |                   |                                                                                         |            +----------+         +---------+
                           |                   |                                         +-----------------------------+                 |
                      +--------+               |  +---------------------+                |            OTO              |                 |
                      | STCv1  |               |  |   ORCHESTRATOR      |                |                             |                 |
                      +--------+               |  |                     |                +-----------------------------+                 |
                                               |  +---------------------+                                                                |
+--------+            +--------+               |                                         +------------------------------+                |
|  VR4   +---BGP------+  ECM   +---------------|                                         |                              |                |           +------------+          +---------+
+--------+            +--------+               |                                         |             ORO              |                +-----------| Aruba BGW-2+---BGP----+  VR6    |
                                               |                                         +------------------------------+                |           +------------+          +---------+
                                               |                                                                                         |
                                               +-----------------------------------------------------------------------------------------+



    Testcase:Advertise  500 OSPF routes from EC(hub) to ORO &
            verify ORO receives these route and redistributes them to BGWs

    Test steps:
                1.Configure OSPF session between ECXS1 and spirent
                2.Verify that spirent injucted 500 routes are shared to ORO  from hub ECs
                3.Verify using the "show ip oap route " command for presence of static routes prefixes configured on step 1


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
        self.exp_routes = 500

    def test_vxoa_tc_46_oro_oto_spirent_verify_500ospf_routes_EC_to_BGW(self):
        self.step.genStep("Create OSPF on ECXS1")
        self.configospf()
        self.spirentConfiguration()
        self.step.genInfo(" Wait for  30  seconds for Spirent configuration to Settle")
        time.sleep(30)
        #self.config_spirent_ospf_inject_routes(self.exp_routes)
        self.config_spirent_ospf_inject_routes(stcv="v1", chasis_index=0, routes_count=self.exp_routes)
        self.step.genInfo(" Wait for  100  seconds")
        time.sleep(100)
        start_ip = str(ipaddress.ip_address(self.drive_data["stc_v1_ospf_start_ip"][0]))
        prefix_list = [f"{start_ip}/32"]
        #verify BGW routes
        self.step.genStep("Verify OAP Routes on BGWs, OAP routes should have Learnt through ORO ")
        self.step.genInfo("\n\n\t\t EC ----> ORO -----> [OSPF routes] BGW \n")
        for i in range(1,self.exp_routes):
            prefix_list.append(f"{str(ipaddress.ip_address(prefix_list[-1].split('/')[0]) + 1)}/32")
        for bgw in [self.vrs[6], self.vrs[7]]:
            self.verifyOAPRoutesOnBGW(bgw, subnet_list=prefix_list, route_type="ospf", mac= self.hubs_mac, exp_routes=self.exp_routes)


    def tearDown(self):
        self.step.genStep("TC 45 : Testcase TearDown")
        if self.stc_flag:
            self.step.genStep("teardown: Disconnecting Spirent")
            self.disconnectSpirent()
        if self.config_ospf_flag:
            self.deleteOSPFInterfaceAreas()
            self.disableOSPFConfig()

