import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import ipaddress

pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.oro_oto_spirent,
    pytest.mark.test_vxoa_tc_45_oro_oto_spirent_verify_500bgp_routes_EC_to_BGW
]
class testVxoaTc45OroOtospirentVerify500BGPRoutesEcToBgw(SystemVxoaOroOtoTemp,TestCase):
    """

    Automation of ORO/OTO feature,sprirent related 500 BGP routes verification.
    author:     ddaneswari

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
                          |                    |                                         +------------------------------+                |           +------------+          +---------+
                          |                    |                                                                                         |
                      +-------+                +-----------------------------------------------------------------------------------------+
                      | STCv2 |
                      +-------+

    Testcase:Advertise 500 BGP routes from EC(hub) to ORO &
            verify ORO receives these route and redistributes them to BGWs

    Test steps:
                1.Configure BGP session between ECM and spirent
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

    def test_vxoa_tc_45_oro_oto_spirent_verify_500bgp_routes_EC_to_BGW(self):
        self.step.genInfo("Configure BGP on ECM")
        peer_ip = self.drive_data['stc_v2_bgp_intf_ip'][0]
        self.deleteBGPNeighbor(peer_ip, self.sps[0])
        self.disableBGPCOnfig()
        self.configBGP()
        sps = self.sps[0]
        asn = self.drive_data['stc_v2_bgp_remote_as'][0]
        self.addBGPNeighbor(sps,peer_ip,asn,"lan0")

        self.spirentConfiguration()
        self.step.genInfo(" Wait for  30  seconds for Spirent configuration to Settle")
        time.sleep(30)

        #self.config_spirent_bgp_inject_routes(routes_count=self.exp_routes)
        self.config_spirent_bgp_inject_routes(stcv="v2", chasis_index=1, routes_count=self.exp_routes)

        self.step.genInfo(" Wait for  60  seconds")
        time.sleep(60)
        start_ip = str(ipaddress.ip_address(self.drive_data["stc_v2_bgp_start_ip"][0]))
        prefix_list = [f"{start_ip}/32"]
        for i in range(1,self.exp_routes):
            prefix_list.append(f"{str(ipaddress.ip_address(prefix_list[-1].split('/')[0]) + 1)}/32")

        #verify BGW routes
        self.step.genStep("Verify OAP Routes on BGWs, OAP routes should have Learnt through ORO ")
        self.step.genInfo("\n\n\t\t EC ----> ORO -----> [BGP routes] BGW \n")
        self.step.genInfo("=========================================================")
        for bgw in [self.vrs[6], self.vrs[7]]:
            self.verifyOAPRoutesOnBGW(bgw, subnet_list=prefix_list, route_type="ibgp", mac= self.hubs_mac, exp_routes=self.exp_routes)


    def tearDown(self):
        self.step.genStep("TC 45 : Testcase TearDown")
        if self.config_bgp_flag:
            self.deleteBGPNeighbor(self.drive_data['stc_v2_bgp_intf_ip'][0], self.sps[0])
            self.disableBGPCOnfig()
        if self.stc_flag:
            self.step.genStep("teardown: Disconnecting Spirent")
            self.disconnectSpirent()


