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
    pytest.mark.test_vxoa_tc_34_OAP_DIRECT_BGW_to_EC_verify_sdwan_fabric_subnet_share
]
class testVxoaTc34OAPDirectBgw2EcVerifySdwanFabricSubnetShare(SystemVxoaOroOtoTemp, SystemVxoaOspfVrf, SystemVxoaBGPvrf, TestCase):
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
                Title: OAP Routes redistribution to SD-WAN Fabric & OAP-Direct (Subnet share Route-map)
               1,Permit OAP-direct route  in SS route-map & verify
               2.Deny OAP-direct routes in SS route-map & verify OAP-Direct routes withdrawn from fabric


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
        # self.vrs = createAllVRInfo()
        self.exp_oap_routes = 3

    def test_vxoa_tc_34_OAP_DIRECT_BGW_to_EC_verify_sdwan_fabric_subnet_share(self):

        self.step.genStep("Permit OAP-Direct route  in SS route-map & verify")
        ret_ss_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sps[0])
        self.step.genInfo("ret_ss_out: %s" % ret_ss_out)
        self.original_ss_out = copy.deepcopy(ret_ss_out)

        self.step.genStep("Verify OAP-DIRECT routes should have been Learnt through ORO on ECs and redistributed to SDWAN Fabric ")
        self.step.genInfo("\n\n\t\t  BGW 1 | BGW 2----> ORO -----> [OAP-DIRECT] ECM == SDWAN FABRIC ----> ECM #HUBS ------> #SPOKES ECXS2 | ECXS3 \n")
        self.step.genInfo("=========================================================================================================================")

        for prefix1 in self.oap_direct_prefix:
            self.verify_sdwan_shared_subnet_routes(self.sps[1], prefix1, self.sps[0]['name'])
            self.verify_sdwan_shared_subnet_routes(self.sps[2], prefix1, self.sps[0]['name'])
            self.verify_sdwan_shared_subnet_routes(self.sps[3], prefix1, self.sps[0]['name'])

        self.step.genStep("Deny OAP-Direct routes in SS route-map & verify OAP-Direct routes withdrawn from fabric")
        for key in ret_ss_out['default_rtmap_to_subsh']['prio']:
            if ret_ss_out['default_rtmap_to_subsh']['prio'][str(key)]['match']['src_proto'] == 'oap-direct':
                ret_ss_out['default_rtmap_to_subsh']['prio'][str(key)]['set']['action'] = 'deny'
        res_ss_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, ret_ss_out, self.sps[0])
        self.step.genInfo("res_ss_out: %s" % res_ss_out)
        assert_equal("Maps updated successfully",res_ss_out)

        time.sleep(60)

        self.step.genStep("Verify OAP-DIRECT routes should have been Learnt through ORO on ECs and withdrawn from  SDWAN Fabric ")
        self.step.genInfo("\n\n\t\t  BGW 1 | BGW 2----> ORO -----> [OAP-DIRECT] ECM SDWAN FABRIC----*****--> #HUBS ---****---> #SPOKES ECXS2 | ECXS3 \n")
        self.step.genInfo("=========================================================================================================================")

        for prefix1 in self.oap_direct_prefix:
            self.verify_sdwan_shared_subnet_routes(self.sps[1], prefix1, self.sps[0]['name'], expected=False)
            self.verify_sdwan_shared_subnet_routes(self.sps[2], prefix1, self.sps[0]['name'], expected=False)
            self.verify_sdwan_shared_subnet_routes(self.sps[3], prefix1, self.sps[0]['name'], expected=False)

        self.step.genStep("Re-Permit OAP-Direct route  in SS route-map & verify")
        res_ss_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.original_ss_out,self.sps[0])
        self.step.genInfo("res_ss_out: %s" % res_ss_out)
        assert_equal("Maps updated successfully", res_ss_out)
        time.sleep(60)

        self.step.genStep("Verify OAP-DIRECT routes should have been Learnt through ORO on ECs and redistributed to SDWAN Fabric ")
        self.step.genInfo("\n\n\t\t  BGW 1 | BGW 2----> ORO -----> [OAP-DIRECT] ECM == SDWAN FABRIC ----> ECM #HUBS ------> #SPOKES ECXS2 | ECXS3 \n")
        self.step.genInfo("=========================================================================================================================")

        for prefix1 in self.oap_direct_prefix:
            self.verify_sdwan_shared_subnet_routes(self.sps[1], prefix1, self.sps[0]['name'])
            self.verify_sdwan_shared_subnet_routes(self.sps[2], prefix1, self.sps[0]['name'])
            self.verify_sdwan_shared_subnet_routes(self.sps[3], prefix1, self.sps[0]['name'])

    def tearDown(self):
        self.step.genStep("TC 31 : Testcase TearDown")
        self.step.genInfo("TC 31 : Restore to  old original subnet share route map")
        res_ss_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.original_ss_out, self.sps[0])
        self.step.genInfo("res_ss_out: %s" % res_ss_out)
        assert_equal("Maps updated successfully",res_ss_out)
        time.sleep(60)
