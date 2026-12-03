import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_bgp_vrf_temp import  SystemVxoaBGPvrf


pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.test_vxoa_tc_06_oro_oto_disable_bgp_verify_OAP_BGP_routes_EC_to_BGW
]
class testVxoaTc06OroOtoDisableBgpVerifyOapBgpRoutesEcToBgw(SystemVxoaOroOtoTemp,SystemVxoaBGPvrf,TestCase):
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
                1.Configure BGP on VR4
                2.Enable BGP on ECM on GMS
                3.Add VR4 as neighbor to ECM and establish BGP session
                4.Verify "Established" state of BGP session VR4 and ECM
                5.Configure Static prefix routes on  VR4
                6.Verify that Static routes are learnt on ECs on GMS
                7.Verify that ECM shares the OSPF to ORO
                8.Verify that OAP-BGP routes are learnt through ORO on BGW1 and BGW2
                9.Verify using the "show ip oap route " command for presence of static routes prefixes configured on step 4
                10.Disable BGP on ECM on GMS
                11.Verify that OAP-BGP routes are withdrawn from ORO as well on BGW1 and BGW2
                12.Re-Enable BGP on ECM on GMS
                13.Verify "Established" state of BGP session VR4 and ECM
                14.After Re-Enabling,Verify that OAP-BGP routes are learnt through ORO on BGW1 and BGW2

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

    def test_vxoa_tc_06_oro_oto_disable_bgp_verify_OAP_BGP_routes_EC_to_BGW(self):
        self.step.genStep("Enable BGP On VR4")
        vr4_cli = ['config t',
                   'ip route %s 255.255.255.0 gigabitEthernet1' % self.vr4_prefix[0].split('/')[0],
                   'ip route %s 255.255.255.0 gigabitEthernet1' % self.vr4_prefix[1].split('/')[0],
                   'ip route %s 255.255.255.0 gigabitEthernet1' % self.vr4_prefix[2].split('/')[0],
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

        # self.step.genStep("Verify that Static routes are learnt on ECs on GMS ")
        # for prefix in self.vr4_prefix:
        #     self.verify_routes(self.sps[0], prefix)


        self.step.genStep("Verify BGP  Routes on BGWs, OA-BGP routes should have Learnt through ORO ")
        self.step.genInfo("\n\n\t\t VR ----> BGP ----> EC ----> ORO -----> [OAP-BGP] BGW \n")
        self.step.genInfo("=========================================================")
        for bgw in [self.vrs[6], self.vrs[7]]:
            self.verifyOAPRoutesOnBGW(bgw, subnet_list=self.vr4_prefix[:3], route_type='ibgp', mac=self.hubs_mac,exp_routes=3)

        self.step.genStep("Disable BGP on ECM hub-2")
        self.DisableBGP(appliance=self.sps[0])
        time.sleep(60)

        self.step.genStep("Verify Routes  on BGWs after disabling BGP on EC , OAP-BGP routes should have been withdrawn on BGWs  ")
        self.step.genInfo("\n\n\t\t VR ----> BGP --**--> EC --**--> ORO --**---> [OAP-BGP] BGW \n")
        self.step.genInfo("=========================================================")
        for bgw in [self.vrs[6], self.vrs[7]]:
            self.verifyOAPRoutesOnBGW(bgw, subnet_list=self.vr4_prefix[:3], route_type='ibgp', mac=self.hubs_mac,exp_routes=0)

        self.step.genStep("Enable BGP on ECM hub-2")
        self.configbgp(appliance=self.sps[0],gms=True,rtr_id=self.bgp_data)
        self.ValidateBGPStatus(self.tb_params['VR4-GIGABITETHERNET1'], self.spsessions[0])
        time.sleep(60)

        self.step.genStep("Verify Routes  on BGWs after Re-Enabling BGP, OAP-BGP routes should have Learnt through ORO on BGWs")
        self.step.genInfo("\n\n\t\t VR ----> BGP ----> EC ----> ORO -----> [OAP-BGP] BGW \n")
        self.step.genInfo("=========================================================")
        for bgw in [self.vrs[6], self.vrs[7]]:
            self.verifyOAPRoutesOnBGW(bgw, subnet_list=self.vr4_prefix[:3], route_type='ibgp', mac=self.hubs_mac,exp_routes=3)

    def tearDown(self):
        self.step.genStep("TC 6 : Testcase TearDown")
        self.step.genStep("Disable BGP On VR4")
        vr4_cli = ['config t',
                   'no router bgp %s'%self.bgp_AS[0],
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr4_prefix[0].split('/')[0],
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr4_prefix[1].split('/')[0],
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr4_prefix[2].split('/')[0],
                   'end']
        for x in vr4_cli:
            self.step.genInfo("Input : Command being executed on  VR4 is :\t %s" %x)
            ret = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR4 is :\n\t %s" %ret)

        self.step.genStep("Disable BGP on ECM on GMS")
        self.DeleteBGPNeighbor(self.sps[0], self.tb_params['VR4-GIGABITETHERNET1'])
        self.DisableBGP(appliance=self.sps[0])
        time.sleep(60)

    def getAllApplianceID(self, sps):
        nepk_list = [self.nepk_dict[sps[0]['name']]]
        self.step.genInfo("Appliance Nepk ids are {}.".format(nepk_list))
        return nepk_list
