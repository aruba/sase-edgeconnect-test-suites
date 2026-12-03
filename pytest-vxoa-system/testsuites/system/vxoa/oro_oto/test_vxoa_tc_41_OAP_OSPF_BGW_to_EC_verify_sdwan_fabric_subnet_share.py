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
    pytest.mark.test_vxoa_tc_41_OAP_OSPF_BGW_to_EC_verify_sdwan_fabric_subnet_share
]
class testVxoaTc41OAPOspfBgw2EcVerifySdwanFabricSubnetShare(SystemVxoaOroOtoTemp, SystemVxoaOspfVrf, SystemVxoaBGPvrf, TestCase):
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
                Title: OAP Routes redistribution to SD-WAN Fabric & OAP-OSPF (Subnet share Route-map)
                1.Permit OAP-OSPF route  in SS route-map & verify
                2.Deny OAP-OSPF routes in SS route-map & verify OAP-Static routes withdrawn from fabric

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

    def test_vxoa_tc_41_OAP_OSPF_BGW_to_EC_verify_sdwan_fabric_subnet_share(self):

        self.step.genStep("Permit OAP-OSPF route  in SS route-map & verify")
        ret_ss_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sps[0])
        self.step.genInfo("ret_ss_out: %s" % ret_ss_out)
        self.original_ss_out = copy.deepcopy(ret_ss_out)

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

        time.sleep(100)

        self.step.genStep("Verify OAP-OSPF routes should have been Learnt through ORO on ECs and redistributed to SDWAN Fabric ")
        self.step.genInfo("\n\n\t\t  VR-5 --|OSPF|--BGW 1----> ORO -----> [OAP-OSPF] ECM == SDWAN FABRIC ----> ECM #HUBS ------> #SPOKES ECXS2 | ECXS3 \n")
        self.step.genInfo("=========================================================================================================================")

        for prefix in self.vr5_prefix[:3]:
            self.verify_subnet(self.sps[0], prefix, route_type='oap_ospf')
            self.verify_subnet(self.sps[1], prefix, route_type='oap_ospf')
            self.verify_sdwan_shared_subnet_routes(self.sps[1], prefix, self.sps[0]['name'])
            self.verify_sdwan_shared_subnet_routes(self.sps[2], prefix, self.sps[0]['name'])
            self.verify_sdwan_shared_subnet_routes(self.sps[3], prefix, self.sps[0]['name'])


        self.step.genStep("Deny OAP-OSPF routes in SS route-map & verify OAP-OSPF routes withdrawn from fabric")
        for key in ret_ss_out['default_rtmap_to_subsh']['prio']:
            if ret_ss_out['default_rtmap_to_subsh']['prio'][str(key)]['match']['src_proto'] == 'oap-ospf':
                ret_ss_out['default_rtmap_to_subsh']['prio'][str(key)]['set']['action'] = 'deny'
        res_ss_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, ret_ss_out, self.sps[0])
        self.step.genInfo("res_ss_out: %s" % res_ss_out)
        assert_equal("Maps updated successfully",res_ss_out)

        time.sleep(60)

        self.step.genStep("Verify OAP-OSPF routes should have been Learnt through ORO on ECs and withdrawn from  SDWAN Fabric ")
        self.step.genInfo("\n\n\t\t  VR-5 --|OSPF|--BGW 1----> ORO -----> [OAP-OSPF] ECM SDWAN FABRIC----*****--> #HUBS ---****---> #SPOKES ECXS2 | ECXS3 \n")
        self.step.genInfo("=========================================================================================================================")

        for prefix1 in self.vr5_prefix[:3]:
            self.verify_sdwan_shared_subnet_routes(self.sps[1], prefix1, self.sps[0]['name'], expected=False)
            self.verify_sdwan_shared_subnet_routes(self.sps[2], prefix1, self.sps[0]['name'], expected=False)
            self.verify_sdwan_shared_subnet_routes(self.sps[3], prefix1, self.sps[0]['name'], expected=False)

        self.step.genStep("Re-Permit OAP-OSPF route  in SS route-map & verify")
        res_ss_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.original_ss_out,self.sps[0])
        self.step.genInfo("res_ss_out: %s" % res_ss_out)
        assert_equal("Maps updated successfully", res_ss_out)
        time.sleep(60)

        self.step.genStep("Verify OAP-OSPF routes should have been Learnt through ORO on ECs and redistributed to SDWAN Fabric ")
        self.step.genInfo("\n\n\t\t  VR-5 --|OSPF|--BGW 1----> ORO -----> [OAP-OSPF] ECM == SDWAN FABRIC ----> ECM #HUBS ------> #SPOKES ECXS2 | ECXS3 \n")
        self.step.genInfo("=========================================================================================================================")

        for prefix in self.vr5_prefix[:3]:
            self.verify_subnet(self.sps[0], prefix, route_type='oap_ospf')
            self.verify_subnet(self.sps[1], prefix, route_type='oap_ospf')
            self.verify_sdwan_shared_subnet_routes(self.sps[1], prefix, self.sps[0]['name'])
            self.verify_sdwan_shared_subnet_routes(self.sps[2], prefix, self.sps[0]['name'])
            self.verify_sdwan_shared_subnet_routes(self.sps[3], prefix, self.sps[0]['name'])

    def tearDown(self):
        self.step.genStep("TC 41 : Testcase TearDown")
        self.step.genStep("disable OSPF on VR5")
        vr5_cli = ['config t',
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr5_prefix[0].split('/')[0],
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr5_prefix[1].split('/')[0],
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr5_prefix[2].split('/')[0],
                   'no router ospf %s' % self.ospf_process[1],
                   'end']
        for x in vr5_cli:
            self.step.genInfo("Input : Command being executed on  VR5 is :\t %s" % x)
            ret = self.vrs[4]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR5 is :\n\t %s" % ret)
        time.sleep(10)

        self.step.genInfo("TC 41 : Restore to  old original subnet share route map")
        res_ss_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.original_ss_out, self.sps[0])
        self.step.genInfo("res_ss_out: %s" % res_ss_out)
        assert_equal("Maps updated successfully",res_ss_out)
        time.sleep(60)
