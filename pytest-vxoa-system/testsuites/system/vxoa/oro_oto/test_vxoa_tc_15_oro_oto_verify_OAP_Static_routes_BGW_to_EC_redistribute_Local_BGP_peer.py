import pytest

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_bgp_vrf_temp import SystemVxoaBGPvrf


pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.test_vxoa_tc_15_oro_oto_verify_OAP_Static_routes_BGW_to_EC_redistribute_Local_BGP_peer
]
class testVxoaTc15OroOtoVerifyOAPStaticBGW2ECRedistributeLocalBGPPeer(SystemVxoaOroOtoTemp, SystemVxoaOspfVrf, SystemVxoaBGPvrf, TestCase):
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
                1. Advertise OAP-Static routes to local BGP peers in "default" segment; verify only OAP-Static routes are advertised to local BGP peers (ibgp|ebgp)
                2. Go to BGW and add a static route (e.g, <redacted-ip>/16); verify appliance learns the route and redistributes to BGP/OSPF/SS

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
        self.bgp_data = self.system_ip_ecm

    def test_vxoa_tc_15_oro_oto_verify_OAP_Static_routes_BGW_to_EC_redistribute_Local_BGP_peer(self):

        self.step.genStep("Enable BGP On VR4")
        vr4_cli = ['config t',
                   'router bgp %s'%self.bgp_AS[0],
                   'neighbor %s remote-as %s'%(self.bgp_neighbor_ips[0], self.bgp_AS[0]),
                   'redistribute connected',
                   'redistribute static',
                   'end']
        for x in vr4_cli:
            self.step.genInfo("Input : Command being executed on  VR4 is :\t %s" %x)
            ret = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR4 is :\n\t %s" %ret)

        self.step.genStep("Enable BGP on ECM on GMS")
        self.configbgp(appliance=self.sps[0],gms=True,rtr_id=self.bgp_data)
        self.addBGPNeighbor(self.sps[0], self.tb_params['VR4-GIGABITETHERNET1'], self.bgp_AS[0], "lan0")
        self.ValidateBGPStatus(self.tb_params['VR4-GIGABITETHERNET1'], self.spsessions[0])

        time.sleep(60)

        self.step.genStep("Verify learnt OAP-STATIC Routes are redistributed from EC to VRs ")
        self.step.genInfo("\n\n\t\t BGW ----> ORO -----> [OAP-STATIC] EC ----> VR \n")
        self.step.genInfo("=========================================================")

        for prefix1, prefix2 in zip(self.bgw1_prefix[:3], self.bgw2_prefix[:3]):
            # self.verifyVrOspfRoutes(self.vrs[4], exp_routes=[prefix.split("/")[0]])
            self.verify_VR_routes(self.vrs[3], prefix1)
            self.verify_VR_routes(self.vrs[3], prefix2)


    def tearDown(self):
        self.step.genStep("TC 15 : Testcase TearDown")
        self.step.genStep("Disable BGP On VR4")
        vr4_cli = ['config t',
                   'no router bgp %s' % self.bgp_AS[0],
                   'end']
        for x in vr4_cli:
            self.step.genInfo("Input : Command being executed on  VR4 is :\t %s" % x)
            ret = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR4 is :\n\t %s" % ret)

        self.step.genStep("Disable BGP on ECM on GMS")
        self.DeleteBGPNeighbor(self.sps[0], self.tb_params['VR4-GIGABITETHERNET1'])
        self.DisableBGP(appliance=self.sps[0])
        time.sleep(60)
