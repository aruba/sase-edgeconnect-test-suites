import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_bgp_vrf_temp import  SystemVxoaBGPvrf


pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.test_vxoa_tc_08_oro_oto_add_loopback_verify_OAP_static_routes_EC_to_BGW
]
class testVxoaTc08OroOtoAddLoopbackVerifyOapBgpRoutesEcToBgw(SystemVxoaOroOtoTemp,SystemVxoaBGPvrf,TestCase):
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
                1.Configure Loopbackss on  hubs ( ECSX1 and ECM )
                2.Verify that Loopback routes are shared to ORO  from hub ECs
                3.Verify that OAP-DIRECT routes are learnt through ORO on BGW1 and BGW2
                4.Verify using the "show ip oap route " command for presence of Loopback routes prefixes configured on step 1

    Supported VXOA version: 9.5
    Feature:                oro, oto
    Keyword:                oro, oto
    Category/Group:         oro_oto

    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("In testcase init")
        self.custom_prompt = r'\(\S+\) \*?\#'
        self.vrs = createAllVRInfo()
        self.exp_oap_routes = 3

    def test_vxoa_tc_08_oro_oto_add_loopback_verify_OAP_static_routes_EC_to_BGW(self):
        self.step.genStep("Add loopback IPs on appliances")
        loopback_data = {self.loopbackIntf[0]: {"admin": True, "ipaddr": self.loopbacks_ecxs1[0].split("/")[0], "nmask": 32, "label": "5", "zone": 0, "vrf_id": 0},
                self.loopbackIntf[1]: {"admin": True, "ipaddr": self.loopbacks_ecxs1[1].split("/")[0], "nmask": 32, "label": "5", "zone": 0, "vrf_id": 0},
                self.loopbackIntf[2]: {"admin": True, "ipaddr": self.loopbacks_ecxs1[2].split("/")[0], "nmask": 32, "label": "5", "zone": 0, "vrf_id": 0}}
        self.update_loopback(self.sps[1], data=loopback_data)
        time.sleep(60)

        self.step.genStep("Verify  Routes on BGWs, loopback OAP-DIRECT routes should have Learnt through ORO ")
        self.step.genInfo("\n\n\t\t EC [Loopback] ----> ORO -----> [OAP-DIRECT] BGW \n")
        self.step.genInfo("=========================================================")
        for bgw in [self.vrs[6], self.vrs[7]]:
            self.verifyOAPRoutesOnBGW(bgw, subnet_list=self.loopbacks_ecxs1, route_type='direct', mac=self.hubs_mac,exp_routes=3)

    def tearDown(self):
        self.step.genStep("TC 8 : Testcase TearDown")
        self.step.genStep("Remove confgiured loopback IPs on appliances")
        loopback_data = applianceGetBySp(RestURL.LOOPBACK, self.sps[1])
        for intf in self.loopbackIntf:
            loopback_data.pop(intf)
        self.update_loopback(self.sps[1], data=loopback_data)
        time.sleep(60)

    def getAllApplianceID(self, sps):
        nepk_list = [self.nepk_dict[sps[0]['name']]]
        self.step.genInfo("Appliance Nepk ids are {}.".format(nepk_list))
        return nepk_list
