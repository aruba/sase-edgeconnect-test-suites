import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_bgp_vrf_temp import  SystemVxoaBGPvrf


pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.test_vxoa_tc_27_OAP_BGP_BGW_to_EC_verify_disable_enable_redistribute_to_EC_OSPF_peer
]
class testVxoaTc27OAPBgpBgwToEcVerifyDisableEnableRedistributeToEcOspfPeer(SystemVxoaOroOtoTemp,SystemVxoaBGPvrf,SystemVxoaOspfVrf,TestCase):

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


    Testcase: 1.Test & verify OAP-BGP routes redistribution to local BGP peer(s)


    Test steps:
            1.Source: OAP-BGP redistribution to local OSPF peer
            2.Test OAP-BGP redistribution to ospf peer with defaults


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
        self.bgp_data = self.system_ip_ecm
        self.custom_prompt = r'\(\S+\) \*?\#'
        self.vrs = createAllVRInfo()
        self.exp_oap_routes = 3

    def test_vxoa_tc_27_OAP_BGP_BGW_to_EC_verify_disable_enable_redistribute_to_EC_OSPF_peer(self):

        self.step.genStep("Enable BGP on VR6 connected to BGW-2")
        vr6_cli = ['config t',
                   'ip route %s 255.255.255.0 gigabitEthernet1' % self.vr6_prefix[0].split('/')[0],
                   'ip route %s 255.255.255.0 gigabitEthernet1' % self.vr6_prefix[1].split('/')[0],
                   'ip route %s 255.255.255.0 gigabitEthernet1' % self.vr6_prefix[2].split('/')[0],
                   'router bgp %s' % self.bgp_AS[1],
                   'neighbor %s remote-as %s' % (self.tb_params['SW-BGW2-VLAN-100'], self.bgp_AS[1]),
                   'redistribute connected',
                   'redistribute static',
                   'end']

        for x in vr6_cli:
            self.step.genInfo("Input : Command being executed on  VR6 is :\t %s" %x)
            ret = self.vrs[5]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR6 is :\n\t %s" %ret)
        time.sleep(100)

        self.step.genStep("Verify  BGP session on VR6  to be in ESTABLISHED state | VR6<----> BGP <----> BGW-2 ")
        self.verifyBGPStatusOnVR(self.tb_params['SW-BGW2-VLAN-100'], self.vrs[5]['vr_sess'])

        self.step.genStep("Verify  OAP Routes on ECs, OAP-BGP routes should have been Learnt through ORO on ECs")
        self.step.genInfo("\n\n\t\t VR-6 ----|| BGP ||----- BGW-2 ----> ORO -----> [OAP-BGP] EC-M \n")
        self.step.genInfo("=============================================================")
        for prefix in self.vr6_prefix[:3]:
            self.verify_subnet(self.sps[0],prefix,route_type='oap_bgp')
            self.verify_subnet(self.sps[1],prefix,route_type='oap_bgp')

        self.step.genStep("enable OSPF on VR1")
        vr1_cli = ['config t',
                   'router ospf %s' % self.ospf_process[0],
                   'network %s 0.0.0.255 area %s' % (self.tb_params['ECXS1-LAN0'], self.ospf_area[0]),
                   'redistribute connected',
                   'redistribute static',
                   'end']
        for x in vr1_cli:
            self.step.genInfo("Input : Command being executed on  VR1 is :\t %s" % x)
            ret = self.vrs[0]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR1 is :\n\t %s" % ret)

        self.step.genStep("Enable OSPF on  ECXS-1 ")
        self.configOspf(self.sps[1], rtr_id=self.system_ip_ecxs1)
        self.addArea(self.sps[1], area='0.0.0.0')
        self.addOspfInterface(self.sps[1], self.dep_interfaces[3], area='0.0.0.0')
        time.sleep(80)
        assert_true(self.isOspfNeighborsStateFull(self.sps[1], neighbors=[self.tb_params['VR1-GIGABITETHERNET1']]))


        self.step.genStep("Verify learnt OAP-OSPF Routes are redistributed from EC to VRs ")
        self.step.genInfo("\n\n\t\t BGW-2----> ORO -----> [OAP-BGP] ECM == ECXS1 ----> VR-1 \n")
        self.step.genInfo("=========================================================")
        # self.vrs[0]['vr_sess'].execute("en")
        self.vrs[0]['vr_sess'].execute("terminal length 0")

        for prefix in self.vr6_prefix[:3]:
            self.verifyVrOspfRoutes(self.vrs[0], exp_routes=[prefix.split("/")[0]])
            # self.verify_VR_routes(self.vrs[0], prefix)

        self.step.genStep("Disable OSPF on ECXS1 on GMS")
        self.disableOspf(self.sps[1], del_areas_intf=False)
        time.sleep(60)

        self.step.genStep("Verify learnt OAP-OSPF Routes are Withdrawn from EC to VRs ")
        self.step.genInfo("\n\n\t\t BGW-2----> ORO -----> [OAP-BGP] ECM == ECXS1--****--> VR-1 \n")
        self.step.genInfo("=========================================================")
        # self.vrs[0]['vr_sess'].execute("en")
        self.vrs[0]['vr_sess'].execute("terminal length 0")

        for prefix in self.vr6_prefix[:3]:
            self.verifyVrOspfRoutesNotPresent(self.vrs[0], exp_routes=[prefix.split("/")[0]])

        self.step.genStep("Re-Enable OSPF on ECXS1 on GMS")
        self.configOspf(self.sps[1], rtr_id=self.system_ip_ecxs1)
        time.sleep(60)
        assert_true(self.isOspfNeighborsStateFull(self.sps[1], neighbors=[self.tb_params['VR1-GIGABITETHERNET1']]))

        self.step.genStep("Verify learnt OAP-OSPF Routes are redistributed from EC to VRs ")
        self.step.genInfo("\n\n\t\t BGW-2----> ORO -----> [OAP-BGP] ECM == ECXS1------> VR-1\n")
        self.step.genInfo("=========================================================")
        # self.vrs[0]['vr_sess'].execute("en")
        self.vrs[0]['vr_sess'].execute("terminal length 0")

        for prefix in self.vr6_prefix[:3]:
            self.verifyVrOspfRoutes(self.vrs[0], exp_routes=[prefix.split("/")[0]])

        self.step.genStep("Disable OSPF On VR-1")
        vr1_cli = ['config t',
                   'no router ospf %s' % self.ospf_process[0],
                   'end']
        for x in vr1_cli:
            self.step.genInfo("Input : Command being executed on  VR1 is :\t %s" % x)
            ret = self.vrs[0]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR1 is :\n\t %s" % ret)

        time.sleep(60)
        self.step.genStep("Verify learnt OAP-OSPF Routes are Withdrawn from EC to VRs ")
        self.step.genInfo("\n\n\t\t BGW-2----> ORO -----> [OAP-BGP] ECM == ECXS1--****--> VR-1 \n")
        self.step.genInfo("=========================================================")
        # self.vrs[0]['vr_sess'].execute("en")
        self.vrs[0]['vr_sess'].execute("terminal length 0")

        for prefix in self.vr6_prefix[:3]:
            self.verifyVrOspfRoutesNotPresent(self.vrs[0], exp_routes=[prefix.split("/")[0]])

        self.step.genStep("Re-enable OSPF on VR-1 connected to ECXS1")

        vr1_cli = ['config t',
                   'router ospf %s' % self.ospf_process[0],
                   'network %s 0.0.0.255 area %s' % (self.tb_params['ECXS1-LAN0'], self.ospf_area[0]),
                   'redistribute connected',
                   'redistribute static',
                   'end']
        for x in vr1_cli:
            self.step.genInfo("Input : Command being executed on  VR1 is :\t %s" % x)
            ret = self.vrs[0]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR1 is :\n\t %s" % ret)

        time.sleep(60)
        assert_true(self.isOspfNeighborsStateFull(self.sps[1], neighbors=[self.tb_params['VR1-GIGABITETHERNET1']]))

        self.step.genStep("Verify learnt OAP-OSPF Routes are redistributed from EC to VRs ")
        self.step.genInfo("\n\n\t\t BGW-2----> ORO -----> [OAP-BGP] ECM == ECXS1--------> VR-1\n")
        self.step.genInfo("=========================================================")
        # self.vrs[0]['vr_sess'].execute("en")
        self.vrs[0]['vr_sess'].execute("terminal length 0")

        for prefix in self.vr6_prefix[:3]:
            self.verifyVrOspfRoutes(self.vrs[0], exp_routes=[prefix.split("/")[0]])

    def tearDown(self):
        self.step.genStep("TC 9 : Testcase TearDown")

        self.step.genStep("Disable BGP on VR6")
        vr6_cli = ['config t',
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr6_prefix[0].split('/')[0],
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr6_prefix[1].split('/')[0],
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr6_prefix[2].split('/')[0],
                   'no router bgp %s' % self.bgp_AS[1],
                   'end']
        for x in vr6_cli:
            self.step.genInfo("Input : Command being executed on  VR6 is :\t %s" %x)
            ret = self.vrs[5]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR6 is :\n\t %s" %ret)
        time.sleep(10)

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

