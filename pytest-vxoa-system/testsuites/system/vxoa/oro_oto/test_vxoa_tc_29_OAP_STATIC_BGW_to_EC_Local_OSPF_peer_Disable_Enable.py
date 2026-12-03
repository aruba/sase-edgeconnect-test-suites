import pytest

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_bgp_vrf_temp import SystemVxoaBGPvrf


pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.test_vxoa_tc_29_OAP_STATIC_BGW_to_EC_Local_OSPF_peer_Disable_Enable
]
class testVxoaTc29OAPStaticBgw2EcLocalOspfPeerDisableEnable(SystemVxoaOroOtoTemp, SystemVxoaOspfVrf, SystemVxoaBGPvrf, TestCase):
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

    def test_vxoa_tc_29_OAP_STATIC_BGW_to_EC_Local_OSPF_peer_Disable_Enable(self):

        self.step.genStep("enable OSPF on VR1")
        vr1_cli = ['config t',
                   'router ospf %s' % self.ospf_process[0],
                   ('network %s 0.0.0.255 area %s') % (self.tb_params['ECXS1-LAN0'], self.ospf_area[0]),
                   'redistribute connected',
                   'redistribute static',
                   'end']
        for x in vr1_cli:
            self.step.genInfo("Input : Command being executed on  VR1 is :\t %s" % x)
            ret = self.vrs[0]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR1 is :\n\t %s" % ret)

        self.step.genStep("Enable OSPF on  EC hub-1")
        self.configOspf(self.sps[1], rtr_id=self.system_ip_ecxs1)
        self.addArea(self.sps[1], area=('0.0.0.0'))
        self.addOspfInterface(self.sps[1], self.dep_interfaces[3], area=('0.0.0.0'))
        time.sleep(80)
        assert_true(self.isOspfNeighborsStateFull(self.sps[1], neighbors=[self.tb_params['VR1-GIGABITETHERNET1']]))

        self.step.genStep("Verify learnt OAP-STATIC Routes are redistributed from EC to VRs ")
        self.step.genInfo("\n\n\t\t BGW-1 == BGW2 ----> ORO -----> [OAP-STATIC] ECXS-1 ----> VR-1 \n")
        self.step.genInfo("=========================================================")
        # self.vrs[0]['vr_sess'].execute("en")
        self.vrs[0]['vr_sess'].execute("terminal length 0")


        for prefix1, prefix2 in zip(self.bgw1_prefix[:3], self.bgw2_prefix[:3]):
            # self.verifyVrOspfRoutes(self.vrs[4], exp_routes=[prefix.split("/")[0]])
            self.verifyVrOspfRoutes(self.vrs[0], exp_routes=[prefix1.split("/")[0]])
            self.verifyVrOspfRoutes(self.vrs[0], exp_routes=[prefix2.split("/")[0]])


        self.step.genStep("Disable OSPF on ECXS1 on GMS")
        self.disableOspf(self.sps[1], del_areas_intf=False)
        time.sleep(80)

        self.step.genStep("Verify learnt OAP-STATIC Routes are Withdrawn from EC to VRs ")
        self.step.genInfo("\n\n\t\t BGW-1 == BGW2 ----> ORO -----> [OAP-STATIC] ECXS-1 --*****--> VR-1 \n\n")
        self.step.genInfo("=========================================================")
        # self.vrs[0]['vr_sess'].execute("en")
        self.vrs[0]['vr_sess'].execute("terminal length 0")

        for prefix1, prefix2 in zip(self.bgw1_prefix[:3], self.bgw2_prefix[:3]):
            # self.verifyVrOspfRoutes(self.vrs[4], exp_routes=[prefix.split("/")[0]])
            self.verifyVrOspfRoutesNotPresent(self.vrs[0], exp_routes=[prefix1.split("/")[0]])
            self.verifyVrOspfRoutesNotPresent(self.vrs[0], exp_routes=[prefix2.split("/")[0]])

        self.step.genStep("Re-Enable OSPF on ECXS1 on GMS")
        self.configOspf(self.sps[1], rtr_id=self.system_ip_ecxs1)
        time.sleep(80)
        assert_true(self.isOspfNeighborsStateFull(self.sps[1], neighbors=[self.tb_params['VR1-GIGABITETHERNET1']]))

        self.step.genStep("Verify learnt OAP-OSPF Routes are redistributed from EC to VRs ")
        self.step.genInfo("\n\n\t\t BGW-1 == BGW2 ----> ORO -----> [OAP-STATIC] ECXS-1 ----> VR-1 \n")
        self.step.genInfo("=========================================================")
        # self.vrs[0]['vr_sess'].execute("en")
        self.vrs[0]['vr_sess'].execute("terminal length 0")

        for prefix1, prefix2 in zip(self.bgw1_prefix[:3], self.bgw2_prefix[:3]):
            self.verifyVrOspfRoutes(self.vrs[0], exp_routes=[prefix1.split("/")[0]])
            self.verifyVrOspfRoutes(self.vrs[0], exp_routes=[prefix2.split("/")[0]])

    def tearDown(self):
        self.step.genStep("TC 29 : Testcase TearDown")
        self.step.genStep("Disable OSPF on VR1")
        vr1_cli = ['config t',
                   'no router ospf %s' % self.ospf_process[0],
                   'end']
        for x in vr1_cli:
            self.step.genInfo("Input : Command being executed on  VR1 is :\t %s" % x)
            ret = self.vrs[0]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR1 is :\n\t %s" % ret)

        self.step.genStep("Disable OSPF on hub ECXS-1 on GMS")
        self.deleteOspfInterface(self.sps[1], interfaces=[self.dep_interfaces[3]])
        self.deleteAreas(self.sps[1], areas=[0])
        self.disableOspf(self.sps[1])
        time.sleep(60)