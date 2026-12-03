import pytest

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_bgp_vrf_temp import SystemVxoaBGPvrf


pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.test_vxoa_tc_10_OAP_EC_to_BGW_verify_local_OSPF_routes_on_bgw_and_remote_opsf_peer_VR
]
class testVxoaTc10OAPEc2BgwVerifyLocalOspfRoutesOnBgwAndRemoteOspfPeerVr(SystemVxoaOroOtoTemp, SystemVxoaOspfVrf, SystemVxoaBGPvrf, TestCase):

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
                Title: Local OSPF routes from EC-to-Central/bgw
                1. Ensure EC (hub/vpnc) redistributes all local OSPF learned routes to Central/BGW by default only in "default" segment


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
        self.custom_prompt = r'\(\S+\) \*?\#'
        self.vrs = createAllVRInfo()
        self.exp_oap_routes = 3

    def test_vxoa_tc_10_OAP_EC_to_BGW_verify_local_OSPF_routes_on_bgw_and_remote_opsf_peer_VR(self):
        self.step.genStep("enable OSPF on VR1")
        vr1_cli = ['config t',
                   'ip route %s 255.255.255.0 gigabitEthernet1' % self.vr1_prefix[0].split('/')[0],
                   'ip route %s 255.255.255.0 gigabitEthernet1' % self.vr1_prefix[1].split('/')[0],
                   'ip route %s 255.255.255.0 gigabitEthernet1' % self.vr1_prefix[2].split('/')[0],
                   'router ospf %s' % self.ospf_process[0],
                   'network %s 0.0.0.255 area %s' % (self.tb_params['ECXS1-LAN0'], self.ospf_area[0]),
                   'redistribute connected',
                   'redistribute static',
                   'end']
        for x in vr1_cli:
            self.step.genInfo(self.vrs[0])
            self.step.genInfo(x)
            self.step.genInfo("Input : Command being executed on  VR1 is :\t %s" %x)
            ret = self.vrs[0]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR1 is :\n\t %s" %ret)

        self.step.genStep("Enable OSPF on  EC hub-1")
        self.configOspf(self.sps[1],rtr_id=self.system_ip_ecxs1)
        self.addArea(self.sps[1], area='0.0.0.0')
        self.addOspfInterface(self.sps[1], self.dep_interfaces[3], area='0.0.0.0')
        time.sleep(100)
        assert_true(self.isOspfNeighborsStateFull(self.sps[1], neighbors=[self.tb_params['VR1-GIGABITETHERNET1']]))

        self.step.genStep("Verify  Routes on BGWs, OAP-OSPF routes should have Learnt through ORO ")
        self.step.genInfo("\n\n\t\t VR ----> OSPF ----> EC ----> ORO -----> [OAP-OSPF] BGW \n")
        self.step.genInfo("=========================================================")
        for bgw in [self.vrs[6], self.vrs[7]]:
            self.verifyOAPRoutesOnBGW(bgw, subnet_list=self.vr1_prefix[:3], route_type='ospf', mac=self.hubs_mac,exp_routes=3)

        self.step.genStep("Verify learnt OAP-OSPF Routes are redistributed from BGW to VRs ")
        self.step.genStep("Enable OSPF on VR5 and establish neighbourship with BGW-1")
        vr5_cli = ['config t',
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
        time.sleep(80)

        self.step.genInfo("\n\n\t\t VR ----> OSPF ----> EC ----> ORO -----> [OAP-OSPF] BGW ----> VR \n")
        self.step.genInfo("=========================================================")
        self.vrs[4]['vr_sess'].execute("en")
        self.vrs[4]['vr_sess'].execute("terminal length 0")

        for prefix in self.vr1_prefix[:3]:
            self.verifyVrOspfRoutes(self.vrs[4], exp_routes=[prefix.split("/")[0]])
            # self.verify_VR_routes(self.vrs[5], prefix)

    def tearDown(self):
        self.step.genStep("TC 10 : Testcase TearDown")
        self.step.genStep("Disable OSPF on VR1")
        vr1_cli = ['config t',
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr1_prefix[0].split('/')[0],
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr1_prefix[1].split('/')[0],
                   'no ip route %s 255.255.255.0 gigabitEthernet1' % self.vr1_prefix[2].split('/')[0],
                   'no router ospf %s' % self.ospf_process[0],
                   'end']
        for x in vr1_cli:
            self.step.genInfo("Input : Command being executed on  VR1 is :\t %s" % x)
            ret = self.vrs[0]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR1 is :\n\t %s" % ret)

        self.step.genStep("disable OSPF on VR5")
        vr5_cli = ['config t',
                   'no router ospf %s' % self.ospf_process[1],
                   'end']
        for x in vr5_cli:
            self.step.genInfo("Input : Command being executed on  VR5 is :\t %s" % x)
            ret = self.vrs[4]['vr_sess'].execute(x)
            self.step.genInfo("output : Command executed on  VR5 is :\n\t %s" % ret)

        self.step.genStep("Disable OSPF on GMS")
        self.deleteOspfInterface(self.sps[1], interfaces=[self.dep_interfaces[3]])
        self.deleteAreas(self.sps[1], areas=[0])
        self.disableOspf(self.sps[1])
        time.sleep(60)
