import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_bgp_vrf_temp import SystemVxoaBGPvrf


pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.test_vxoa_tc_19_OAP_DIRECT_BGW_to_EC_Disable_Enable_Local_BGP_peer
]
class testVxoaTc17OAPDirectBGW2ECLocalBGPPeer(SystemVxoaOroOtoTemp, SystemVxoaOspfVrf, SystemVxoaBGPvrf, TestCase):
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
                1.Disable|Eanble BGP peer & verify OAP-connnect routes redistribution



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
        self.rt_map = {'10': {'self': 10, 'comment': '', 'enabled': True, 'gms_marked': False,
                         'match': {'src_proto': 'OAP_DIRECT'}, 'set': {'action': 'permit'}}}

    def test_vxoa_tc_19_OAP_DIRECT_BGW_to_EC_Disable_Enable_Local_BGP_peer(self):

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

        self.step.genStep("Get outbound bgp route map and add rule to allow OAP-DIRECT")
        self.cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[0])
        self.new_data = copy.deepcopy(self.cur_data)
        self.new_data['default_rtmap_bgp_outbound_br']['prio'].update(self.rt_map)
        res = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.new_data,self.sps[0])
        assert_equal(res, 'Maps updated successfully')
        time.sleep(60)
        self.ValidateBGPStatus(self.tb_params['VR4-GIGABITETHERNET1'], self.spsessions[0])

        time.sleep(30)

        self.step.genStep("Verify learnt OAP-DIRECT Routes are redistributed from EC to VRs ")
        self.step.genInfo("\n\n\t\t BGW ----> ORO -----> [OAP-DIRECT] EC ----> VR \n")
        self.step.genInfo("=========================================================")

        for prefix1 in self.oap_direct_prefix:
            self.verify_VR_routes(self.vrs[3], prefix1)

        self.step.genStep("Disable BGP On VR4")
        vr4_cli = ['config t',
                   'no router bgp %s' % self.bgp_AS[0],
                   'end']
        for x in vr4_cli:
            self.step.genInfo("Input : Command being executed on  VR4 is :\t %s" % x)
            ret = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR4 is :\n\t %s" % ret)
        time.sleep(60)

        self.step.genStep("Verify learnt OAP-DIRECT Routes are WITHDRAWN from EC to VRs ")
        self.step.genInfo("\n\n\t\t BGW ----> ORO -----> [OAP-DIRECT] EC --****--> VR \n")
        self.step.genInfo("=========================================================")

        for prefix1 in self.oap_direct_prefix:
            ret1 = self.verify_VR_routes(self.vrs[3], prefix1)
            assert_false(ret1)

        self.step.genStep("RE-Enable BGP On VR4")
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
        time.sleep(60)
        self.ValidateBGPStatus(self.tb_params['VR4-GIGABITETHERNET1'], self.spsessions[0])

        time.sleep(30)

        self.step.genStep("Verify learnt OAP-DIRECT Routes are redistributed from EC to VRs ")
        self.step.genInfo("\n\n\t\t BGW ----> ORO -----> [OAP-DIRECT] EC ----> VR \n")
        self.step.genInfo("=========================================================")

        for prefix1 in self.oap_direct_prefix:
            self.verify_VR_routes(self.vrs[3], prefix1)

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

        self.step.genStep("Restore outbound bgp route map to default")
        res = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.cur_data,self.sps[0])
        assert_equal(res, 'Maps updated successfully')

        self.step.genStep("Disable BGP on ECM on GMS")
        self.DeleteBGPNeighbor(self.sps[0], self.tb_params['VR4-GIGABITETHERNET1'])
        self.DisableBGP(appliance=self.sps[0])
        time.sleep(60)
