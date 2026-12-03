import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.system_mega_tun_helpers import *
from testsuites.system.common.system_helpers import *
from testsuites.system.common.Flowlib import *
from conftest import assert_equal
import pdb
import re
import pprint
import time


pytestmark = [
    pytest.mark.lpbk123,
    pytest.mark.mfirst,
    pytest.mark.systemtest_vxoa_bgp_multihop,
    pytest.mark.loopbackO,
    pytest.mark.Test_ipv4_Multihop_30_VR6_Loopback_redisConnectStatic_interfaceDown_up
]
class Test_ipv4_Multihop_30_VR6_Loopback_redisConnectStatic_interfaceDown_up(SystemVxoaBGPMultiHop, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            (" SP1 skips VR2 to have ibgp with VR6 by using loopback, SP1 has management route to reach VR6 loopback " + lab_credentials.get('ip_3083') + "/32, VR6 has static route to reach SP1 loopback 198.1.1.1."))
        self.step.genInfo(
            (" VR6 redistributes " + lab_credentials.get('ip_0018') + " to SP1, SP1 config static route to reach " + lab_credentials.get('ip_0018') + " NH, SP1 has " + lab_credentials.get('ip_0018') + " UP because SP1 can reach " + lab_credentials.get('ip_0018') + " nexthop. "))
        self.step.genInfo(" Loopback interface down. SP1 doesn't have these routes, SP1 withdraw routes from SP2. ")

    def test_ipv4_Multihop_30_VR6_Loopback_redisConnectStatic_interfaceDown_up(self):

        self.step.genStep(" Build overlay between SP1 and SP2. ")
        self.BuildOverlay()

        self.Config_SP1_lo0()

        self.step.genInfo(" Cleanup bgp config, cleanup static route in SP1. ")
        self.cleanup_SP1_bgpConfig()
        self.cleanup_SP1_static_routes()

        self.BGPMultiHop_VR6_VR2_VR5()

        self.Shut_VR6g2()
        self.VR7_SP1_interf_40()

        self.step.genStep(" Clean up VR6 static routes. ")
        self.VRs_delete_static(0, self.sp1lo0, ("255.255.255.255"))
        self.VRs_delete_static(0, self.lan2_zero, ("255.255.255.0"))
        self.VRs_delete_static(0, self.vra2g2_zero, ("255.255.255.0"))
        self.VRs_delete_static(0, self.tga1_eth1_zero, ("255.255.255.0"))
        self.VRs_delete_static(0, self.vr6static, ("255.255.255.255"))
        self.VRs_delete_static(0, self.vr6static2, ("255.255.255.255"))
        self.VRs_delete_static(0, self.vr6static3, ("255.255.255.255"))
        self.VRs_delete_static(0, self.vr6static4, ("255.255.255.255"))
        self.VRs_delete_static(0, self.static1, ("255.255.255.255"))

        self.step.genStep(" Clean up VR2 static routes. ")
        self.VRs_delete_static(1, self.sp1lo0, ("255.255.255.255"))
        self.VRs_delete_static(1, self.lan2_zero, ("255.255.255.0"))
        self.VRs_delete_static(1, self.vr2static, ("255.255.255.255"))
        self.VRs_delete_static(1, self.vr2static2, ("255.255.255.255"))
        self.VRs_delete_static(1, self.vr7lo0, ("255.255.255.255"))

        self.step.genStep(
            " In VR2, config a static route to reach SP1 loopback. Also a static route to reach VR6 loopback. ")
        self.config_VR2_static_to_VR6_SP1_loopback()

        self.step.genStep(" In VR2, config a static route to reach 10.21.80/24 ")
        self.config_VR2_static_to_tga3Eth1()

        self.step.genStep(" Config management routes in SP1 in order to reach VR6 loopback interface. ")
        self.config_SP1_mgmtRoute_to_VR6Loopback()

        self.step.genStep(" Config loopback on VR6, SP1 and form ibgp by using these loopbacks. ")
        self.config_VR6_SP1Lan0_ibgp_loopback()

        self.step.genStep(" Config VR5 ebgp SP1 Wan2. ")
        self.config_VR5_SP1Wan2_ebgp()

        self.step.genStep(" Config static route in VR6 and redistribute to bgp. ")
        self.VR6_redis_Connect_Static_to_SP1_loopback()

        self.step.genStep(" Config SP1 has static route to reach the VR6 route next hop. ")
        self.config_SP1_staticRoute_toReach_rouet_nexthop(self.tga3Eth1_with_32, self.vra2_g2)

        self.step.genStep(" Check SP1 has VR6 route. ")
        self.SP1_has_THE_route(self.vr6static_32)

        self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0018') + " is up. "))
        self.Remote_route_UP_in_SP1(self.vr6static_32)

        self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0018') + "/32 has correct next hop resolved. "))
        self.Remote_route_nextHop_status_in_SP1(self.vr6static_32, self.vra2_g2)

        self.step.genStep(" Check SP1 %s has VR6 route nexthop resolved.")
        self.LpBack_Find_remote_connected_IP_SP1_resolved(self.vr6static_32, self.vra2_g2)

        self.step.genStep(" Check SP1 has %s route - direct connect interface. " % self.vra6g7_with_zero)
        self.SP1_has_THE_route(self.vra6g7_with_zero)

        self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra6g7_with_zero)
        self.Remote_route_UP_in_SP1(self.vra6g7_with_zero)

        self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra6g7_with_zero)
        self.Remote_route_nextHop_status_in_SP1(self.vra6g7_with_zero, self.vra2_g2)

        self.step.genStep(" Check SP1 has %s route - the interface ibgp peer with. " % self.vra6g5_with_zero)
        self.LpBack_find_route_in_SP1(self.vra6g5_with_zero)

        self.step.genStep(
            " Check SP1 %s has correct resolved nexthop - the interface ibgp peer with. " % self.vra6g5_with_zero)
        self.LpBack_Find_remote_connected_IP_SP1_resolved(self.vra6g5_with_zero, self.vra2_g2)

        self.step.genStep(" Check SP1 %s status is up - the interface ibgp peer with. " % self.vra6g5_with_zero)
        self.LpBack_Find_remote_connected_IP_status_SP1(self.vra6g5_with_zero)

        self.step.genStep(" Check SP1 has %s route - direct connect interface. " % self.vra6g3_with_zero)
        self.SP1_has_THE_route(self.vra6g3_with_zero)

        self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra6g3_with_zero)
        self.Remote_route_UP_in_SP1(self.vra6g3_with_zero)

        self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra6g3_with_zero)
        self.Remote_route_nextHop_status_in_SP1(self.vra6g3_with_zero, self.vra2_g2)

        self.step.genStep(" Check SP1 has %s route - direct connect interface. " % self.vra6g4_with_zero)
        self.SP1_has_THE_route(self.vra6g4_with_zero)

        self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra6g4_with_zero)
        self.Remote_route_UP_in_SP1(self.vra6g4_with_zero)

        self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra6g4_with_zero)
        self.Remote_route_nextHop_status_in_SP1(self.vra6g4_with_zero, self.vra2_g2)

        self.step.genStep(" Check SP1 has %s route - direct connect interface. " % self.vra6g6_with_zero)
        self.SP1_has_THE_route(self.vra6g6_with_zero)

        self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra6g6_with_zero)
        self.Remote_route_UP_in_SP1(self.vra6g6_with_zero)

        self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra6g6_with_zero)
        self.Remote_route_nextHop_status_in_SP1(self.vra6g6_with_zero, self.vra2_g2)

        rt6 = self.out1 = self.vrs[0]['vr_sess'].execute('show arp')
        rt6 = self.out1 = self.vrs[1]['vr_sess'].execute('show arp')
        rt6 = self.out1 = self.vrs[2]['vr_sess'].execute('show arp')

        self.step.genStep(" SP1 enable bgp to remote SP. ")
        if not self.beyond_821x:
            self.ospfc = ['system auto-subnet bgp-redistribute enable']
        else:
            self.ospfc = ['rtmap custom_rtmap_to_subsh 20 set setstr action:permit']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" SP2 has %s route. " % self.vr6static_32)
        self.SP2_has_THE_route(self.vr6static_32)

        self.step.genStep(" Check SP2 %s status is UP. " % self.vr6static_32)
        self.Remote_route_UP_in_SP2(self.vr6static_32)

        rt6 = self.out1 = self.vrs[0]['vr_sess'].execute('show arp')
        rt6 = self.out1 = self.vrs[1]['vr_sess'].execute('show arp')
        rt6 = self.out1 = self.vrs[2]['vr_sess'].execute('show arp')

        self.step.genStep(" SP2 has %s route - VR6 direct interface. " % self.vra6_g7)
        self.SP2_has_THE_route(self.vra6g7_with_zero)

        self.step.genStep(" Check SP2 %s status is UP. " % self.vra6_g7)
        self.Remote_route_UP_in_SP2(self.vra6g7_with_zero)

        # self.step.genStep(" SP2 has %s route - VR6 direct interface. " % self.vra6_g5)
        # self.SP2_has_THE_route(self.vra6g5_with_zero)

        # self.step.genStep(" Check SP2 %s status is UP. " % self.vra6_g5)
        # self.Remote_route_UP_in_SP2(self.vra6g5_with_zero)

        # self.step.genStep(" SP2 has %s route. " % self.vra6g3_with_zero)
        # self.SP2_has_THE_route(self.vra6g3_with_zero)

        # self.step.genStep(" Check SP2 has %s and status is UP. " % self.vra6g3_with_zero)
        # self.Remote_route_UP_in_SP2(self.vra6g3_with_zero)

        self.step.genStep(" SP2 has %s route. " % self.vra6g4_with_zero)
        self.SP2_has_THE_route(self.vra6g4_with_zero)

        self.step.genStep(" Check SP2 has %s and status is UP. " % self.vra6g4_with_zero)
        self.Remote_route_UP_in_SP2(self.vra6g4_with_zero)

        rt6 = self.out1 = self.vrs[0]['vr_sess'].execute('show arp')
        rt6 = self.out1 = self.vrs[1]['vr_sess'].execute('show arp')
        rt6 = self.out1 = self.vrs[2]['vr_sess'].execute('show arp')

        self.step.genStep(" SP2 has %s route. " % self.vra6g6_with_zero)
        self.SP2_has_THE_route(self.vra6g6_with_zero)

        self.step.genStep(" Check SP2 has %s and status is UP. " % self.vra6g6_with_zero)
        self.Remote_route_UP_in_SP2(self.vra6g6_with_zero)

        self.step.genStep((" Check VR5 has " + lab_credentials.get('ip_0018') + "/32, 10.21.127/24, 10.21.62/24, 10.21.126, 10.21.80, 10.21.81 . "))
        self.VR5_has_the_route(self.vr6static_32)
        self.VR5_has_the_route(self.vra6g5_with_zero)
        self.VR5_has_the_route(self.vra6g7_with_zero)
        self.VR5_has_the_route(self.vra6g3_with_zero)
        self.VR5_has_the_route(self.vra6g4_with_zero)
        self.VR5_has_the_route(self.vra6g6_with_zero)

        # loopback interface down issue: VXOA-51185, VXOA-51254, workaround is to delete the interface for now.
        self.step.genStep("Loopback interface down. SP1 doesn't have these routes. ")
        # self.ospfc = ['interface lo0 shutdown']
        self.ospfc = ['no interface lo0 virtual loopback']
        self.sp1.config_SP_OSPF(self.ospfc)

        time.sleep(60)

        self.step.genStep(" Check SP1 has NO VR6  %s route. " % self.vr6static_32)
        self.SP1_has_NO_THE_route(self.vr6static_32)

        # self.step.genStep(" Check SP1 has NO %s route. " % self.vra6g5_with_zero)
        # self.SP1_has_NO_THE_route(self.vra6g5_with_zero)

        self.step.genStep(" Check SP1 has NO %s route. " % self.vra6g7_with_zero)
        self.SP1_has_NO_THE_route(self.vra6g7_with_zero)

        self.step.genStep(" Check SP1 has NO %s route. " % self.vra6g4_with_zero)
        self.SP1_has_NO_THE_route(self.vra6g4_with_zero)

        self.step.genStep(" Check SP1 has NO %s route. " % self.vra6g6_with_zero)
        self.SP1_has_NO_THE_route(self.vra6g6_with_zero)

        rt6 = self.out1 = self.vrs[0]['vr_sess'].execute('show arp')
        rt6 = self.out1 = self.vrs[1]['vr_sess'].execute('show arp')
        rt6 = self.out1 = self.vrs[2]['vr_sess'].execute('show arp')

        time.sleep(60)
        self.step.genStep(" Check SP2 has NO VR6  %s route. " % self.vr6static_32)
        self.SP2_has_NO_THE_route(self.vr6static_32)

        self.step.genStep(" Check SP2 has NO %s route. " % self.vra6g5_with_zero)
        self.SP2_has_NO_THE_route(self.vra6g5_with_zero)

        self.step.genStep(" Check SP2 has NO %s route. " % self.vra6g7_with_zero)
        self.SP2_has_NO_THE_route(self.vra6g7_with_zero)

        self.step.genStep(" Check SP2 has NO %s route. " % self.vra6g4_with_zero)
        self.SP2_has_NO_THE_route(self.vra6g4_with_zero)

        self.step.genStep(" Check SP2 has NO %s route. " % self.vra6g6_with_zero)
        self.SP2_has_NO_THE_route(self.vra6g6_with_zero)

        rt6 = self.out1 = self.vrs[0]['vr_sess'].execute('show arp')
        rt6 = self.out1 = self.vrs[1]['vr_sess'].execute('show arp')
        rt6 = self.out1 = self.vrs[2]['vr_sess'].execute('show arp')

        self.step.genStep(
            (" Check VR5 does not have " + lab_credentials.get('ip_0018') + "/32, 10.21.127/24, 10.21.62/24, 10.21.126, 10.21.80, 10.21.81 . "))
        self.VR5_has_NO_the_route(self.vr6static_32)
        self.VR5_has_NO_the_route(self.vra6g5_with_zero)
        self.VR5_has_NO_the_route(self.vra6g7_with_zero)
        self.VR5_has_NO_the_route(self.vra6g3_with_zero)
        self.VR5_has_NO_the_route(self.vra6g4_with_zero)
        self.VR5_has_NO_the_route(self.vra6g6_with_zero)

        # # loopback interface up
        # self.step.genStep(" SP1 enable bgp to remote SP. ")
        # self.ospfc = ['no interface lo0 shutdown']
        # self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genInfo("Create loopback interface lo0 in SP1")
        self.ospfc = [('interface lo0 virtual loopback ipaddress %s netmask 255.255.255.255') % self.sp1lo0]
        self.sp1.config_SP_OSPF(self.ospfc)
        time.sleep(15)

        # get VR6 and SP1 ibgp up
        self.vr2cli = ["config t", "no router bgp 120", "bgp router-id %s" % self.vra6routerid, "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.ospfc = ['no bgp neighbor %s remote-as 120 %s' % (self.vr6lo0, self.peer_type_keyword)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.vr2cli = ["config t", "router bgp 120", "bgp router-id %s" % self.vra6routerid,
                       "neighbor %s remote-as 120" % self.sp1lo0, "neigh %s update-source loopback 0" % self.sp1lo0,
                       "neighbor %s soft-reconfiguration inbound" % self.sp1lo0, "redistribute connected",
                       "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.ospfc = ['bgp neighbor %s remote-as 120 %s' % (self.vr6lo0, self.peer_type_keyword)]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vr6lo0, 0)

        self.step.genStep("Verify SP1 loopback 0, VRA2 loopback 0 iBGP is established ")
        bgpup = self.sp1.verifyBGPPeerState(self.vr6lo0)
        if bgpup == 1:
            self.step.genInfo(' == SP1 Loopback 0 ibgp with VRA6 loopback 0 is UP.')
        else:
            self.step.genInfo('== SP1 Loopback0 ibgp with VRA6 loopback 0 is NOT up. ==')
            assert_equal(bgpup, '1')

            # get VR5 and SP1 ebgp up
        self.vr2cli = ["config t", "no router bgp 200", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.ospfc = ['no bgp neighbor %s remote-as 200 %s' % (self.vra5_g3, self.peer_type_keyword), 'bgp enable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.vr2cli = ["config t", "router bgp 200", "bgp router-id %s" % self.vra5routerid,
                       "neighbor %s remote-as 120" % self.sp1_wan2,
                       "neighbor %s soft-reconfiguration inbound" % self.sp1_wan2, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.ospfc = ['bgp neighbor %s remote-as 200 %s' % (self.vra5_g3, self.peer_type_keyword)]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vra5_g3, 0)

        self.step.genStep("Verify SP1 Wan2, VRA5 EBGP is established ")
        bgpup = self.sp1.verifyBGPPeerState(self.vra5_g3)
        if bgpup == 1:
            self.step.genInfo(' == SP1 Wan2 ebgp with VRA5 is UP.')
        else:
            self.step.genInfo('== SP1 Wan2 ebgp with VRA5 is NOT up. ==')
            assert_equal(bgpup, '1')

        self.step.genStep(" Check SP1 has VR6 route. ")
        self.SP1_has_THE_route(self.vr6static_32)

        self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0018') + " is up. "))
        self.Remote_route_UP_in_SP1(self.vr6static_32)

        self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0018') + "/32 has correct next hop resolved. "))
        self.Remote_route_nextHop_status_in_SP1(self.vr6static_32, self.vra2_g2)

        self.step.genStep(" Check SP1 %s has VR6 route nexthop resolved.")
        self.LpBack_Find_remote_connected_IP_SP1_resolved(self.vr6static_32, self.vra2_g2)

        self.step.genStep(" Check SP1 has %s route - direct connect interface. " % self.vra6g7_with_zero)
        self.SP1_has_THE_route(self.vra6g7_with_zero)

        self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra6g7_with_zero)
        self.Remote_route_UP_in_SP1(self.vra6g7_with_zero)

        self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra6g7_with_zero)
        self.Remote_route_nextHop_status_in_SP1(self.vra6g7_with_zero, self.vra2_g2)

        self.step.genStep(" Check SP1 has %s route - the interface ibgp peer with. " % self.vra6g5_with_zero)
        self.LpBack_find_route_in_SP1(self.vra6g5_with_zero)

        self.step.genStep(
            " Check SP1 %s has correct resolved nexthop - the interface ibgp peer with. " % self.vra6g5_with_zero)
        self.LpBack_Find_remote_connected_IP_SP1_resolved(self.vra6g5_with_zero, self.vra2_g2)

        self.step.genStep(" Check SP1 %s status is up - the interface ibgp peer with. " % self.vra6g5_with_zero)
        self.LpBack_Find_remote_connected_IP_status_SP1(self.vra6g5_with_zero)

        # self.step.genStep(" Check SP1 has %s route - direct connect interface. " % self.vra6g3_with_zero)
        # self.SP1_has_THE_route(self.vra6g3_with_zero)

        # self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra6g3_with_zero)
        # self.Remote_route_UP_in_SP1(self.vra6g3_with_zero)

        # self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra6g3_with_zero)
        # self.Remote_route_nextHop_status_in_SP1(self.vra6g3_with_zero, self.vra2_g2)

        rt6 = self.out1 = self.vrs[0]['vr_sess'].execute('show arp')
        rt6 = self.out1 = self.vrs[1]['vr_sess'].execute('show arp')
        rt6 = self.out1 = self.vrs[2]['vr_sess'].execute('show arp')

        self.step.genStep(" Check SP1 has %s route - direct connect interface. " % self.vra6g4_with_zero)
        self.SP1_has_THE_route(self.vra6g4_with_zero)

        self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra6g4_with_zero)
        self.Remote_route_UP_in_SP1(self.vra6g4_with_zero)

        self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra6g4_with_zero)
        self.Remote_route_nextHop_status_in_SP1(self.vra6g4_with_zero, self.vra2_g2)

        self.step.genStep(" Check SP1 has %s route - direct connect interface. " % self.vra6g6_with_zero)
        self.SP1_has_THE_route(self.vra6g6_with_zero)

        self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra6g6_with_zero)
        self.Remote_route_UP_in_SP1(self.vra6g6_with_zero)

        self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra6g6_with_zero)
        self.Remote_route_nextHop_status_in_SP1(self.vra6g6_with_zero, self.vra2_g2)

        self.step.genStep(" SP1 enable bgp to remote SP. ")
        if not self.beyond_821x:
            self.ospfc = ['system auto-subnet bgp-redistribute enable']
        else:
            self.ospfc = ['rtmap custom_rtmap_to_subsh 20 set setstr action:permit']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" SP2 has %s route. " % self.vr6static_32)
        self.SP2_has_THE_route(self.vr6static_32)

        self.step.genStep(" Check SP2 %s status is UP. " % self.vr6static_32)
        self.Remote_route_UP_in_SP2(self.vr6static_32)

        self.step.genStep(" SP2 has %s route - VR6 direct interface. " % self.vra6_g7)
        self.SP2_has_THE_route(self.vra6g7_with_zero)

        self.step.genStep(" Check SP2 %s status is UP. " % self.vra6_g7)
        self.Remote_route_UP_in_SP2(self.vra6g7_with_zero)

        rt6 = self.out1 = self.vrs[0]['vr_sess'].execute('show arp')
        rt6 = self.out1 = self.vrs[1]['vr_sess'].execute('show arp')
        rt6 = self.out1 = self.vrs[2]['vr_sess'].execute('show arp')

        # self.step.genStep(" SP2 has %s route - VR6 direct interface. " % self.vra6_g5)
        # self.SP2_has_THE_route(self.vra6g5_with_zero)

        # self.step.genStep(" Check SP2 %s status is UP. " % self.vra6_g5)
        # self.Remote_route_UP_in_SP2(self.vra6g5_with_zero)

        # self.step.genStep(" SP2 has %s route. " % self.vra6g3_with_zero)
        # self.SP2_has_THE_route(self.vra6g3_with_zero)

        # self.step.genStep(" Check SP2 has %s and status is UP. " % self.vra6g3_with_zero)
        # self.Remote_route_UP_in_SP2(self.vra6g3_with_zero)

        self.step.genStep(" SP2 has %s route. " % self.vra6g4_with_zero)
        self.SP2_has_THE_route(self.vra6g4_with_zero)

        self.step.genStep(" Check SP2 has %s and status is UP. " % self.vra6g4_with_zero)
        self.Remote_route_UP_in_SP2(self.vra6g4_with_zero)

        rt6 = self.out1 = self.vrs[0]['vr_sess'].execute('show arp')
        rt6 = self.out1 = self.vrs[1]['vr_sess'].execute('show arp')
        rt6 = self.out1 = self.vrs[2]['vr_sess'].execute('show arp')

        self.step.genStep(" SP2 has %s route. " % self.vra6g6_with_zero)
        self.SP2_has_THE_route(self.vra6g6_with_zero)

        self.step.genStep(" Check SP2 has %s and status is UP. " % self.vra6g6_with_zero)
        self.Remote_route_UP_in_SP2(self.vra6g6_with_zero)

        self.step.genStep((" Check VR5 has " + lab_credentials.get('ip_0018') + "/32, 10.21.127/24, 10.21.62/24, 10.21.126, 10.21.80, 10.21.81 . "))
        self.VR5_has_the_route(self.vr6static_32)
        self.VR5_has_the_route(self.vra6g5_with_zero)
        self.VR5_has_the_route(self.vra6g7_with_zero)
        self.VR5_has_the_route(self.vra6g3_with_zero)
        self.VR5_has_the_route(self.vra6g4_with_zero)
        self.VR5_has_the_route(self.vra6g6_with_zero)

    def tearDown(self):
        self.No_Shut_VR6g2()
        self.cleanup_SP1_bgpConfig()
        self.delete_Overlay()
        self.ospfc = ['no bgp neighbor %s ' % self.vr6lo0, 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /32 %s' % (self.vr6lo0, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no subnet %s nexthop %s' % (self.tga3Eth1_with_32, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.Delete_SP1_lo0()
        self.cleanup_SP1_static_routes()

        vrc4 = ['config t', 'no router bgp 120', ('no ip route ' + lab_credentials.get('ip_0018') + ' 255.255.255.255'), 'no interface lo0',
                'no route-map 1116', 'no ip prefix-list 1116', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', ('no ip route %s 255.255.255.0 %s') % (self.lan0_zero, self.vra2_g4), 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', ('no ip route %s 255.255.255.0 %s') % (self.sp1lo0, self.vra2_g4), 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', ('no ip route %s 255.255.255.255') % self.sp1lo0, 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        vrc4 = ['config t', ('no ip route %s 255.255.255.255') % self.vr6lo0, 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
