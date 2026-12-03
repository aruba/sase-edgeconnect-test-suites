import pytest

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_bgp_vrf_temp import SystemVxoaBGPvrf


pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.test_vxoa_tc_22_OAP_OSPF_BGW_to_EC_redistribute_Local_BGP_peer
]
class testVxoaTc22OapOspfBGW2ECRedistributeLocalBGPPeer(SystemVxoaOroOtoTemp, SystemVxoaOspfVrf, SystemVxoaBGPvrf, TestCase):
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
                1. Test & verify OAP-OSPF redistribution to local BGP peer(s) with default settings
                2. Disable|Eanble BGP process in "default" & verify OAP-OSPF routes redistribution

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

    def test_vxoa_tc_22_OAP_OSPF_BGW_to_EC_redistribute_Local_BGP_peer(self):

        self.step.genStep("enable OSPF on VR5")
        vr5_cli = ['config t',
                   'ip route %s 255.255.255.0 gigabitEthernet1' % self.vr5_prefix[0].split('/')[0],
                   'ip route %s 255.255.255.0 gigabitEthernet1' % self.vr5_prefix[1].split('/')[0],
                   'ip route %s 255.255.255.0 gigabitEthernet1' % self.vr5_prefix[2].split('/')[0],
                   'router ospf %s' % self.ospf_process[1],
                   'network %s 0.0.0.255 area %s' % (self.tb_params['SW-BGW1-VLAN-100'], self.ospf_area[0]),
                   'redistribute connected',
                   'redistribute static',
                   'end']
        for x in vr5_cli:
            # self.step.genInfo(self.vrs[4])
            # self.step.genInfo(x)
            self.step.genInfo("Input : Command being executed on  VR5 is :\t %s" % x)
            ret = self.vrs[4]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR5 is :\n\t %s" % ret)

        self.step.genStep("Enable BGP On VR4")
        vr4_cli = ['config t',
                   'router bgp %s' % self.bgp_AS[0],
                   'neighbor %s remote-as %s' % (self.bgp_neighbor_ips[0], self.bgp_AS[0]),
                   'redistribute connected',
                   'redistribute static',
                   'end']

        for x in vr4_cli:
            self.step.genInfo("Input : Command being executed on  VR4 is :\t %s" % x)
            ret = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR4 is :\n\t %s" % ret)

        self.step.genStep("Enable BGP on ECM on GMS")
        self.configbgp(appliance=self.sps[0], gms=True, rtr_id=self.bgp_data)
        self.addBGPNeighbor(self.sps[0], self.tb_params['VR4-GIGABITETHERNET1'], self.bgp_AS[0], "lan0")
        time.sleep(60)
        self.ValidateBGPStatus(self.tb_params['VR4-GIGABITETHERNET1'], self.spsessions[0])

        time.sleep(30)

        self.step.genStep("Verify learnt OAP-OSPF Routes are redistributed from EC to VRs ")
        self.step.genInfo("\n\n\t\t BGW-1----> ORO -----> [OAP-OSPF] EC ----> VR-4 \n")
        self.step.genInfo("=========================================================")

        for prefix1 in self.vr5_prefix[:3]:
            self.verify_VR_routes(self.vrs[3], prefix1)

        self.step.genStep("Disable BGP on ECM on GMS")
        # self.DeleteBGPNeighbor(self.sps[0], self.tb_params['VR4-GIGABITETHERNET1'])
        self.DisableBGP(appliance=self.sps[0])
        time.sleep(60)

        self.step.genStep("Verify learnt OAP-OSPF Routes are withdrawn from EC to VRs ")
        self.step.genInfo("\n\n\t\t BGW-1----> ORO -----> [OAP-OSPF] EC --**** --> VR-4 \n")
        self.step.genInfo("=========================================================")

        for prefix1 in self.vr5_prefix[:3]:
            ret1 = self.verify_VR_routes(self.vrs[3], prefix1)
            assert_false(ret1)

        self.step.genStep("Re-Enable BGP on ECM on GMS")
        self.configbgp(appliance=self.sps[0],gms=True,rtr_id=self.bgp_data)
        # self.addBGPNeighbor(self.sps[0], self.tb_params['VR4-GIGABITETHERNET1'], self.bgp_AS[0], "lan0")
        time.sleep(60)
        self.ValidateBGPStatus(self.tb_params['VR4-GIGABITETHERNET1'], self.spsessions[0])

        time.sleep(30)

        self.step.genStep("Verify learnt OAP-OSPF Routes are redistributed from EC to VRs ")
        self.step.genInfo("\n\n\t\t BGW-1----> ORO -----> [OAP-OSPF] EC ----> VR-4 \n")
        self.step.genInfo("=========================================================")

        for prefix1 in self.vr5_prefix[:3]:
            self.verify_VR_routes(self.vrs[3], prefix1)

        self.step.genStep("Disable BGP Niegbor on ECM on GMS")
        self.DeleteBGPNeighbor(self.sps[0], self.tb_params['VR4-GIGABITETHERNET1'])
        # self.DisableBGP(appliance=self.sps[0])

        self.step.genStep("Verify learnt OAP-OSPF Routes are withdrawn from EC to VRs ")
        self.step.genInfo("\n\n\t\t BGW-1----> ORO -----> [OAP-OSPF] EC --**** --> VR-4 \n")
        self.step.genInfo("=========================================================")
        time.sleep(60)

        for prefix1 in self.vr5_prefix[:3]:
            ret1 = self.verify_VR_routes(self.vrs[3], prefix1)
            assert_false(ret1)

        self.step.genStep("Re-Enable BGP Neighbor on ECM on GMS")
        # self.configbgp(appliance=self.sps[0], gms=True, rtr_id=self.bgp_data)
        self.addBGPNeighbor(self.sps[0], self.tb_params['VR4-GIGABITETHERNET1'], self.bgp_AS[0], "lan0")
        time.sleep(60)
        self.ValidateBGPStatus(self.tb_params['VR4-GIGABITETHERNET1'], self.spsessions[0])

        time.sleep(30)

        self.step.genStep("Verify learnt OAP-OSPF Routes are redistributed from EC to VRs ")
        self.step.genInfo("\n\n\t\t BGW-1----> ORO -----> [OAP-OSPF] EC ----> VR-4 \n")
        self.step.genInfo("=========================================================")

        for prefix1 in self.vr5_prefix[:3]:
            self.verify_VR_routes(self.vrs[3], prefix1)


    def tearDown(self):
        self.step.genStep("TC 22 : Testcase TearDown")
        self.vrs = createAllVRInfo()
        self.step.genStep("disable OSPF on VR5")
        vr5_cli = ['config t',
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr5_prefix[0].split('/')[0],
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr5_prefix[1].split('/')[0],
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr5_prefix[2].split('/')[0],
                   'no router ospf %s' % self.ospf_process[1],
                   'end']
        for x in vr5_cli:
            # self.step.genInfo(self.vrs[4])
            # self.step.genInfo(x)
            self.step.genInfo("Input : Command being executed on  VR5 is :\t %s" % x)
            ret = self.vrs[4]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR5 is :\n\t %s" % ret)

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

