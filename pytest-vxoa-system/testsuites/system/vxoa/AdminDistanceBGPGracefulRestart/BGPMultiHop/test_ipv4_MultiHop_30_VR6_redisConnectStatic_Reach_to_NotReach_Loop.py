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
    pytest.mark.vr6CSrtonLp,
    pytest.mark.two123,
    pytest.mark.systemtest_vxoa_bgp_multihop,
    pytest.mark.connS1,
    pytest.mark.Test_ipv4_Multihop_30_VR6_redisConnectStatic_Reach_to_NotReach_Loop
]
class Test_ipv4_Multihop_30_VR6_redisConnectStatic_Reach_to_NotReach_Loop(SystemVxoaBGPMultiHop, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            (" Loop. SP1 skips VR2 to have ibgp with VR6, VR6 redistribute " + lab_credentials.get('ip_0018') + "/32 to SP1. SP1 has mgmt route to VR6_G5 in order to have ibgp peer up. VR6 has static route to reach SP1_lan0.  "))
        self.step.genInfo(
            (" SP1 has static route to reach " + lab_credentials.get('ip_0018') + " next hop 10.21.80, check SP1, SP2 have all the routes and up. SP1 delete static route to " + lab_credentials.get('ip_0018') + " nexthop. SP1 " + lab_credentials.get('ip_0018') + " has down status."))

    def test_ipv4_Multihop_30_VR6_redisConnectStatic_Reach_to_NotReach_Loop(self):

        self.step.genInfo(" Cleanup bgp config, cleanup static route in SP1. ")
        self.cleanup_SP1_bgpConfig()
        self.cleanup_SP1_static_routes()

        self.BGPMultiHop_VR6_VR2()
        self.Shut_VR6g2()
        self.step.genStep(" Config management routes in SP1 in order to reach VR6 g5 interface. ")
        self.config_SP1_mgmtRoute_to_VR6g5()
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

        self.step.genStep(" VR6 config static route to SP1 lan0. ")
        self.config_VR6_static_to_SP1_Lan0()

        self.step.genStep(" Config ibgp between SP1 Lan0 and VR6 G5. ")
        # self.config_VR6_SP1Lan0_ibgp()

        self.isok = self.config_VR6_SP1Lan0_ibgp_1()

        for y in range(3):
            if self.isok == 0:
                self.step.genInfo(" ** hit the bgp not establish bug again **")
                self.step.genInfo(" Delete SP1 bgp config. ")
                self.ospfc = ['no bgp neighbor %s remote-as 120 %s' % (self.vra6_g5, self.peer_type_keyword), 'bgp disable']
                self.sp1.config_SP_OSPF(self.ospfc)
                self.step.genInfo(" Delete VR6 bgp config. ")
                self.vr2cli = ["config t", "no router bgp 120", "exit"]
                for x in self.vr2cli:
                    self.vrs[0]['vr_sess'].execute(x, timeout=180)

                self.step.genInfo(" SP1 config BGP . ")
                self.ospfc = ['bgp enable', 'bgp neighbor %s remote-as 120 %s' % (self.vra6_g5, self.peer_type_keyword)]
                self.sp1.config_SP_OSPF(self.ospfc)
                self.sp1.configRouteMapOnSP(self.vra6_g5, 0)

                self.step.genInfo(" VR6 config bgp. ")
                self.vr2cli = ["config t", "router bgp 120", "bgp router-id %s" % self.vra6routerid,
                               "neighbor %s remote-as 120" % self.sp1_lan0,
                               "neigh %s soft-reconfiguration inbound" % self.sp1_lan0, "exit", "exit"]
                for x in self.vr2cli:
                    self.vrs[0]['vr_sess'].execute(x, timeout=180)

                self.isok = self.chk_VR6_SP1Lan0_bgp()
            else:
                self.step.genInfo(" VR6 SP1 bgp establish. ")
                break

        if self.isok == 0:
            self.step.genInfo(" VR6 SP1 bgp not establish.")
            raise AssertionError(" VR6 SP1 bgp not establish.")

        self.step.genStep(" Config static route in VR6 and redistribute to bgp. ")
        self.VR6_redis_Connect_Static_to_SP1()

        for self.x1 in range(5):
            self.step.genInfo(" *********************** Loop Number: %s starts ************************" % self.x1)

            self.step.genStep(" Config SP1 has static route to reach the VR6 route next hop. ")
            self.config_SP1_staticRoute_toReach_rouet_nexthop(self.tga3Eth1_with_32, self.vra2_g2)

            self.step.genStep(" Check SP1 has VR6 route. ")
            self.SP1_has_THE_route(self.vr6static_32)

            self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0018') + "/32 and status is UP. "))
            self.Remote_route_UP_in_SP1(self.vr6static_32)

            self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0018') + "/32 has correct next hop resolved. "))
            self.Remote_route_nextHop_status_in_SP1(self.vr6static_32, self.vra2_g2)

            self.vrs[0]['vr_sess'].execute("show arp", timeout=180)
            self.vrs[1]['vr_sess'].execute("show arp", timeout=180)

            self.step.genStep(" Check SP1 has %s route - direct connect interface. " % self.vra6g7_with_zero)
            self.SP1_has_THE_route(self.vra6g7_with_zero)

            self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra6g7_with_zero)
            self.Remote_route_UP_in_SP1(self.vra6g7_with_zero)

            self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra6g7_with_zero)
            self.Remote_route_nextHop_status_in_SP1(self.vra6g7_with_zero, self.vra2_g2)

            # self.step.genStep(" Check SP1 has %s route - the interface ibgp peer with. " % self.vra6g5_with_zero)
            # self.Find_remote_connected_IP_SP1_subnetTable(self.vra6g5_with_zero)

            # self.step.genStep(" Check SP1 has %s and status is UP - the interface ibgp peer with. " % self.vra6g5_with_zero)
            # self.Find_remote_connected_IP_status_SP1(self.vra6g5_with_zero)

            # self.step.genStep(" Check SP1 %s has correct resolved nexthop - the interface ibgp peer with. " % self.vra6g5_with_zero)
            # self.Find_remote_connected_IP_SP1_resolved(self.vra6g5_with_zero, self.vra2_g2)

            self.step.genStep(" Check SP1 has %s route - direct connect interface. " % self.vra6g3_with_zero)
            self.SP1_has_THE_route(self.vra6g3_with_zero)

            self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra6g3_with_zero)
            self.Remote_route_UP_in_SP1(self.vra6g3_with_zero)

            self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra6g3_with_zero)
            self.Remote_route_nextHop_status_in_SP1(self.vra6g3_with_zero, self.vra2_g2)

            self.vrs[0]['vr_sess'].execute("show arp", timeout=180)
            self.vrs[1]['vr_sess'].execute("show arp", timeout=180)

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

            self.step.genStep(" SP1 delete static route to %s " % self.tga3Eth1_with_zero)
            self.ospfc = ['no subnet %s nexthop %s' % (self.tga3Eth1_with_32, self.vra2_g2)]
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genStep(" Check SP1 has %s route. " % self.vr6static_32)
            self.SP1_has_THE_route(self.vr6static_32)

            self.step.genStep(" Check SP1 has %s route with DOWN status. " % self.vr6static_32)
            self.Remote_route_DOWN_in_SP1(self.vr6static_32)

            self.vrs[0]['vr_sess'].execute("show arp", timeout=180)
            self.vrs[1]['vr_sess'].execute("show arp", timeout=180)

            self.step.genStep(" Check SP1 has %s route - direct connect interface. " % self.vra6g7_with_zero)
            self.SP1_has_THE_route(self.vra6g7_with_zero)

            self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra6g7_with_zero)
            self.Remote_route_UP_in_SP1(self.vra6g7_with_zero)

            self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra6g7_with_zero)
            self.Remote_route_nextHop_status_in_SP1(self.vra6g7_with_zero, self.vra2_g2)

            # self.step.genStep(" Check SP1 has %s route - the interface ibgp peer with. " % self.vra6g5_with_zero)
            # self.Find_remote_connected_IP_SP1_subnetTable(self.vra6g5_with_zero)

            # self.step.genStep(" Check SP1 has %s and status is UP - the interface ibgp peer with. " % self.vra6g5_with_zero)
            # self.Find_remote_connected_IP_status_SP1(self.vra6g5_with_zero)

            # self.step.genStep(" Check SP1 %s has correct resolved nexthop - the interface ibgp peer with. " % self.vra6g5_with_zero)
            # self.Find_remote_connected_IP_SP1_resolved(self.vra6g5_with_zero, self.vra2_g2)

            self.step.genStep(" Check SP1 has %s route - direct connect interface. " % self.vra6g3_with_zero)
            self.SP1_has_THE_route(self.vra6g3_with_zero)

            self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra6g3_with_zero)
            self.Remote_route_UP_in_SP1(self.vra6g3_with_zero)

            self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra6g3_with_zero)
            self.Remote_route_nextHop_status_in_SP1(self.vra6g3_with_zero, self.vra2_g2)

            self.vrs[0]['vr_sess'].execute("show arp", timeout=180)
            self.vrs[1]['vr_sess'].execute("show arp", timeout=180)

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

            self.vrs[0]['vr_sess'].execute("show arp", timeout=180)
            self.vrs[1]['vr_sess'].execute("show arp", timeout=180)

            self.step.genInfo(" *********************** Loop Number: %s ends ************************" % self.x1)

    def tearDown(self):
        self.No_Shut_VR6g2()
        self.cleanup_SP1_bgpConfig()
        # self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        self.ospfc = ['no bgp neighbor %s ' % self.vra6_g5, 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /24 %s' % (self.vra6g5_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /32 %s' % (self.vra6_g5, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /32 %s' % (self.vr6static_32, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no subnet %s nexthop %s' % (self.tga3Eth1_with_32, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.cleanup_SP1_static_routes()

        vrc4 = ['config t', 'no router bgp 120', ('no ip route ' + lab_credentials.get('ip_0018') + ' 255.255.255.255'), 'no interface lo0',
                'no route-map 1116', 'no ip prefix-list 1116', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', ('no ip route %s 255.255.255.0 %s') % (self.lan0_zero, self.vra2_g4), 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
