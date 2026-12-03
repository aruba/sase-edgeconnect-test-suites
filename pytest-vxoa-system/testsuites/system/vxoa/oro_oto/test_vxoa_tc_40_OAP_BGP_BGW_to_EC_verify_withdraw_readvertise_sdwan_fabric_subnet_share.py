import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_bgp_vrf_temp import SystemVxoaBGPvrf


pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.testcases_31_to_44,
    pytest.mark.test_vxoa_tc_40_OAP_BGP_BGW_to_EC_verify_withdraw_readvertise_sdwan_fabric_subnet_share
]
class testVxoaTc40OAPBgpBgw2EcVerifyWithdrawReadvertiseSdwanFabricSubnetShare(SystemVxoaOroOtoTemp, SystemVxoaOspfVrf, SystemVxoaBGPvrf, TestCase):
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
                Title: OAP Routes redistribution to SD-WAN Fabric & OAP-BGP (Subnet share Route-map)
                1.Withdraw OAP-BGP routes (from BGW) & verify OAP-BGP routes withdrawn from SS
                2.Re-advertise OAP-BGP routes & verify they're SS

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

    def test_vxoa_tc_40_OAP_BGP_BGW_to_EC_verify_withdraw_readvertise_sdwan_fabric_subnet_share(self):

        self.step.genStep("Permit OAP-BGP route  in SS route-map & verify")
        ret_ss_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sps[0])
        self.step.genInfo("ret_ss_out: %s" % ret_ss_out)
        self.original_ss_out = copy.deepcopy(ret_ss_out)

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
        time.sleep(80)

        self.step.genStep("Verify  BGP session on VR6  to be in ESTABLISHED state | VR6<----> BGP <----> BGW-2 ")
        self.verifyBGPStatusOnVR(self.tb_params['SW-BGW2-VLAN-100'], self.vrs[5]['vr_sess'])


        self.step.genStep("Verify OAP-BGP routes should have been Learnt through ORO on ECs and redistributed to SDWAN Fabric ")
        self.step.genInfo("\n\n\t\t  VR-6 --|BGP|--BGW 2----> ORO -----> [OAP-BGP] ECM == SDWAN FABRIC ----> ECM #HUBS ------> #SPOKES ECXS2 | ECXS3 \n")
        self.step.genInfo("=========================================================================================================================")

        for prefix in self.vr6_prefix[:3]:
            self.verify_subnet(self.sps[0],prefix,route_type='oap_bgp')
            self.verify_subnet(self.sps[1],prefix,route_type='oap_bgp')
            self.verify_sdwan_shared_subnet_routes(self.sps[1], prefix, self.sps[0]['name'])
            self.verify_sdwan_shared_subnet_routes(self.sps[2], prefix, self.sps[0]['name'])
            self.verify_sdwan_shared_subnet_routes(self.sps[3], prefix, self.sps[0]['name'])


        self.step.genStep("Withdraw OAP-BGP routes (from BGW) ")

        vr6_cli = ['config t',
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr6_prefix[0].split('/')[0],
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr6_prefix[1].split('/')[0],
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr6_prefix[2].split('/')[0],
                   'end']

        for x in vr6_cli:
            self.step.genInfo("Input : Command being executed on  VR6 is :\t %s" % x)
            ret = self.vrs[5]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR6 is :\n\t %s" % ret)

        time.sleep(60)

        self.step.genStep("Verify OAP-BGP routes should have been withdrawn  from ORO as well as withdrawn from  SDWAN Fabric ")
        self.step.genInfo("\n\n\t\t  VR-6 -----***----|BGP|----***---BGW 2---***--> ORO --****---> [OAP-BGP] ECM SDWAN FABRIC----*****--> #HUBS ---****---> #SPOKES ECXS2 | ECXS3 \n")
        self.step.genInfo("=========================================================================================================================")

        for prefix1 in self.vr6_prefix[:3]:
            self.verify_subnet(self.sps[0], prefix1, route_type='oap_bgp', expected=False)
            self.verify_subnet(self.sps[1], prefix1, route_type='oap_bgp', expected=False)
            self.verify_sdwan_shared_subnet_routes(self.sps[1], prefix1, self.sps[0]['name'], expected=False)
            self.verify_sdwan_shared_subnet_routes(self.sps[2], prefix1, self.sps[0]['name'], expected=False)
            self.verify_sdwan_shared_subnet_routes(self.sps[3], prefix1, self.sps[0]['name'], expected=False)

        self.step.genStep("Re-ADD  BGP routes on VR-6 and advertise OAP-BGP route from BGW-2")
        vr6_cli = ['config t',
                   'ip route %s 255.255.255.0 gigabitEthernet1' % self.vr6_prefix[0].split('/')[0],
                   'ip route %s 255.255.255.0 gigabitEthernet1' % self.vr6_prefix[1].split('/')[0],
                   'ip route %s 255.255.255.0 gigabitEthernet1' % self.vr6_prefix[2].split('/')[0],
                   'end']

        for x in vr6_cli:
            self.step.genInfo("Input : Command being executed on  VR6 is :\t %s" % x)
            ret = self.vrs[5]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR6 is :\n\t %s" % ret)
        time.sleep(80)

        self.step.genStep("Verify OAP-BGP routes should have been Learnt through ORO on ECs and redistributed to SDWAN Fabric ")
        self.step.genInfo("\n\n\t\t  VR-6 --|BGP|--BGW 2----> ORO -----> [OAP-BGP] ECM == SDWAN FABRIC ----> ECM #HUBS ------> #SPOKES ECXS2 | ECXS3 \n")
        self.step.genInfo("=========================================================================================================================")

        for prefix in self.vr6_prefix[:3]:
            self.verify_subnet(self.sps[0], prefix, route_type='oap_bgp')
            self.verify_subnet(self.sps[1], prefix, route_type='oap_bgp')
            self.verify_sdwan_shared_subnet_routes(self.sps[1], prefix, self.sps[0]['name'])
            self.verify_sdwan_shared_subnet_routes(self.sps[2], prefix, self.sps[0]['name'])
            self.verify_sdwan_shared_subnet_routes(self.sps[3], prefix, self.sps[0]['name'])

    def tearDown(self):
        self.step.genStep("TC 40: Testcase TearDown")
        self.step.genStep("Disable BGP on VR6")
        vr6_cli = ['config t',
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr6_prefix[0].split('/')[0],
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr6_prefix[1].split('/')[0],
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr6_prefix[2].split('/')[0],
                   'no router bgp %s' % self.bgp_AS[1],
                   'end']
        for x in vr6_cli:
            self.step.genInfo("Input : Command being executed on  VR6 is :\t %s" % x)
            ret = self.vrs[5]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR6 is :\n\t %s" % ret)
        time.sleep(10)
        self.step.genInfo("TC 31 : Restore to  old original subnet share route map")
        res_ss_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.original_ss_out, self.sps[0])
        self.step.genInfo("res_ss_out: %s" % res_ss_out)
        assert_equal("Maps updated successfully",res_ss_out)
        time.sleep(60)
