import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_bgp_vrf_temp import  SystemVxoaBGPvrf


pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.test_vxoa_tc_21_verify_OAP_BGP_BGW_to_EC_disable_enable_Local_VR_BGP_peer
]
class testVxoaTc21VerifyOAPBgpBgw2EcDisableEnableLocalVRBgpPeer(SystemVxoaOroOtoTemp,SystemVxoaBGPvrf,TestCase):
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


    Testcase: 1.Disable|Eanble BGP peer & verify OAP-BGP routes redistribution


    Test steps:
                1.Configure BGP on VR6
                2.Verify "Established" state of BGP session bwtween VR6 and BGW2
                3.Configure Static prefix routes on  VR6
                5.Verify that OAP-BGP routes are learnt on ECs on GMS  through ORO
                6.Configure BGP on VR4
                7.Enable BGP on ECM on GMS
                8.Add VR4 as neighbor to ECM and establish BGP session
                9.Verify "Established" state of BGP session between VR4 and ECM
                10.Verify that OAP-BGP routes are redisrtibuted to remote VR4
                11.Verify the presence of prefix configured on Step 3 in VR4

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

    def test_vxoa_tc_21_verify_OAP_BGP_BGW_to_EC_disable_enable_Local_VR_BGP_peer(self):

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

        self.step.genStep("Verify  OAP Routes on ECs, OAP-BGP routes should have been Learnt through ORO on ECs")
        self.step.genInfo("\n\n\t\t VR-6 ----|| BGP ||----- BGW-2 ----> ORO -----> [OAP-BGP] EC-M \n")
        self.step.genInfo("=============================================================")
        for prefix in self.vr6_prefix[:3]:
            self.verify_subnet(self.sps[0],prefix,route_type='oap_bgp')
            self.verify_subnet(self.sps[1],prefix,route_type='oap_bgp')

        self.step.genStep("enable BGP on VR4 connected to EC-M")
        vr4_cli = ['config t',
                   'router bgp %s' % self.bgp_AS[0],
                   'neighbor %s remote-as %s' % (self.bgp_neighbor_ips[0], self.bgp_AS[0]),
                   'redistribute connected',
                   'redistribute static',
                   'end']
        for x in vr4_cli:
            self.step.genInfo("Input : Command being executed on  VR4 is :\t %s" %x)
            ret = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR4 is :\n\t %s" %ret)

        self.step.genStep("enable BGP on GMS on ECM-HUb2")
        self.configbgp(appliance=self.sps[0],gms=True,rtr_id=self.bgp_data)
        self.addBGPNeighbor(self.sps[0], self.tb_params['VR4-GIGABITETHERNET1'], 100, "lan0")
        time.sleep(80)

        self.step.genStep("Verify  BGP status to be ESTABLISHED state between ECM and VR4 ")
        self.ValidateBGPStatus(self.tb_params['VR4-GIGABITETHERNET1'], self.spsessions[0])
        self.verifyBGPStatusOnVR(self.tb_params['ECM-LAN0'], self.vrs[3]['vr_sess'])

        self.step.genStep("Verify EC redistributes OAP-BGP Routes to VR ")
        self.step.genInfo("\n\n\t\t VR-6 ----|| BGP ||----> BGW-2 ----> ORO -----> [OAP-BGP] EC-M----> VR-4\n")
        self.step.genInfo("=========================================================")
        for prefix in self.vr6_prefix[:3]:
            self.verify_VR_routes(self.vrs[3], prefix)

        self.step.genStep("Disable BGP On VR4")
        vr4_cli = ['config t',
                   'no router bgp %s'%self.bgp_AS[0],
                   'end']
        for x in vr4_cli:
            self.step.genInfo("Input : Command being executed on  VR4 is :\t %s" %x)
            ret = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR4 is :\n\t %s" %ret)

        time.sleep(60)

        self.step.genStep("Verify EC WITHDRAWS OAP-BGP Routes to VR ")
        self.step.genInfo("\n\n\t\t VR-6 ----|| BGP ||----> BGW-2 ----> ORO -----> [OAP-BGP] EC-M---******-----> VR-4\n")
        self.step.genInfo("=========================================================")
        for prefix in self.vr6_prefix[:3]:
            ret1 = self.verify_VR_routes(self.vrs[3], prefix)
            assert_false(ret1)

        self.step.genStep("Re-enable BGP on VR4 connected to EC-M")
        vr4_cli = ['config t',
                   'router bgp %s' % self.bgp_AS[0],
                   'neighbor %s remote-as %s' % (self.bgp_neighbor_ips[0], self.bgp_AS[0]),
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

        self.step.genStep("Verify EC redistributes OAP-BGP Routes to VR ")
        self.step.genInfo("\n\n\t\t VR-6 ----|| BGP ||----> BGW-2 ----> ORO -----> [OAP-BGP] EC-M----> VR-4\n")
        self.step.genInfo("=========================================================")
        for prefix in self.vr6_prefix[:3]:
            self.verify_VR_routes(self.vrs[3], prefix)


    def tearDown(self):
        self.step.genStep("TC 21 : Testcase TearDown")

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

        self.step.genStep("Disable BGP On VR4")
        vr4_cli = ['config t',
                   'no router bgp %s'%self.bgp_AS[0],
                   'end']
        for x in vr4_cli:
            self.step.genInfo("Input : Command being executed on  VR4 is :\t %s" %x)
            ret = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR4 is :\n\t %s" %ret)

        self.step.genStep("Disable BGP on ECM on GMS")
        self.DeleteBGPNeighbor(self.sps[0], self.tb_params['VR4-GIGABITETHERNET1'])
        self.DisableBGP(appliance=self.sps[0])
        time.sleep(60)

