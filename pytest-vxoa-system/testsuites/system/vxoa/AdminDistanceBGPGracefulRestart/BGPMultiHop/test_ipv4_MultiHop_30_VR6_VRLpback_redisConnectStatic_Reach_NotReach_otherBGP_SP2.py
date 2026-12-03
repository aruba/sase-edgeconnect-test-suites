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
    pytest.mark.bgpmultihop_mini_regression,
    pytest.mark.vr6lpback3,
    pytest.mark.mfirst,
    pytest.mark.systemtest_vxoa_bgp_multihop,
    pytest.mark.connS1,
    pytest.mark.vrloopbackG,
    pytest.mark.Test_ipv4_Multihop_30_VR6Lpback_redisConnectStatic_Reach_NotReach_otherBGP_SP2
]
class Test_ipv4_Multihop_30_VR6Lpback_redisConnectStatic_Reach_NotReach_otherBGP_SP2(SystemVxoaBGPMultiHop,
                                                                                     TestCase):
    """
    VXOA-:
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            (" SP1 skips VR2 to have ibgp with VR6, VR6 redistribute " + lab_credentials.get('ip_0018') + "/32 and connected to SP1. SP1 has mgmt route to VR6_G5 in order to have ibgp peer up. VR6 has static route to reach SP1_lan0.  "))
        self.step.genInfo(
            (" SP1 only do one level recursive look up. So although SP1 has 10.21.80/24, it still needs to a static route to reach " + lab_credentials.get('ip_0018') + "/32."))
        self.step.genInfo(
            (" SP1 has no static route to reach " + lab_credentials.get('ip_0018') + " next hop or has static route to reach " + lab_credentials.get('ip_0018') + " next hop, to make a loop. "))

    def test_ipv4_Multihop_30_VR6Lpback_redisConnectStatic_Reach_NotReach_otherBGP_SP2(self):

        self.step.genInfo(" Cleanup bgp config, cleanup static route in SP1. ")

        self.cleanup_SP1_bgpConfig()
        self.cleanup_SP1_static_routes()

        self.BuildOverlay()

        self.BGPMultiHop_VR6_VR2_VR5()

        self.Shut_VR6g2()
        self.step.genStep(" Config management routes in SP1 in order to reach VR6 loopback interface. ")
        self.config_SP1_mgmtRoute_to_VR6Loopback()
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

        self.step.genStep(" Config VR2 to reach VR6 lo0 %s " % self.vr6lo0)
        self.config_VR2Reach_SPLan0_VR6Loopback()

        self.step.genInfo(" Create loopback interface in VR6.")
        self.vr2cli = ["config t", "interface loopback 0", ("ip address %s 255.255.255.255") % self.vr6lo0, "exit",
                       "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.step.genStep(" VR6 config static route to SP1 lan0. ")
        self.config_VR6_static_to_SP1_Lan0()

        self.step.genStep(" Config ibgp between SP1 Lan0 and VR6 loopback. ")
        # self.config_VR6Loopback_SP1Lan0_ibgp()
        self.isok5 = self.config_VR6Loopback_SP1Lan0_ibgp_1()

        for y in range(3):
            if self.isok5 == 0:
                self.step.genInfo(" Hit the bgp not establish bug. ")
                self.out1 = self.spsessions[0].execute('no bgp neighbor %s ' % self.vr6lo0)
                self.out1 = self.spsessions[0].execute('bgp disable ')
                vrc4 = ['config t', 'no router bgp 120', 'exit']
                for x in vrc4:
                    self.vrs[3]['vr_sess'].execute(x)
                time.sleep(3)
                self.out1 = self.spsessions[0].execute('bgp enable ')
                self.isok5 = self.config_VR6Loopback_SP1Lan0_ibgp_1()
            else:
                break
        if self.isok5 == 0:
            raise AssertionError(" VR6 loopback SP1 Lan0 bgp not establish. ")

        self.step.genStep(" Config VR5 ebgp SP1 Wan2. ")
        # self.config_VR5_SP1Wan2_ebgp()
        self.isok5 = self.config_VR5_SP1Wan2_ebgp_1()
        for y in range(3):
            if self.isok5 == 0:
                self.step.genInfo(" Hit the bgp not establish bug. ")
                self.out1 = self.spsessions[0].execute('no bgp neighbor %s ' % self.vr16lo0)
                vrc4 = ['config t', 'no router bgp 200', 'exit']
                for x in vrc4:
                    self.vrs[3]['vr_sess'].execute(x)
                time.sleep(3)

                self.isok5 = self.config_VR5_SP1Wan2_ebgp_1()
            else:
                break
        if self.isok5 == 0:
            raise AssertionError(" VR6 loopback SP1 Lan0 bgp not establish. ")

        self.step.genStep(" Config static route in VR6 and redistribute to bgp. ")
        self.VR6_redis_Connect_Static_to_SP1()

        self.step.genStep(" Config SP1 has static route to reach the VR6 route next hop. ")
        self.config_SP1_staticRoute_toReach_rouet_nexthop(self.tga3Eth1_with_32, self.vra2_g2)

        self.step.genStep(" Check SP1 has %s VR6 route. " % self.vr6static_32)
        self.SP1_has_THE_route(self.vr6static_32)

        self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0018') + "/32 and status is UP. "))
        self.Remote_route_UP_in_SP1(self.vr6static_32)

        self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0018') + "/32 has correct next hop resolved. "))
        self.Remote_route_nextHop_status_in_SP1(self.vr6static_32, self.vra2_g2)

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

        # SP1 enable bgp subnet share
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

        self.step.genStep(" SP2 has %s route. " % self.vra6g4_with_zero)
        self.SP2_has_THE_route(self.vra6g4_with_zero)

        self.step.genStep(" Check SP2 has %s and status is UP. " % self.vra6g4_with_zero)
        self.Remote_route_UP_in_SP2(self.vra6g4_with_zero)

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

        # SP1 delete the static route to reach <redacted-ip> next hop
        self.ospfc = ['no subnet %s nexthop %s' % (self.tga3Eth1_with_32, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Check SP1 has %s route. " % self.vr6static_32)
        self.SP1_has_THE_route(self.vr6static_32)

        self.step.genStep(" Check SP1 has %s route with DOWN status. " % self.vr6static_32)
        self.Remote_route_DOWN_in_SP1(self.vr6static_32)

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

        # check SP2 has no <redacted-ip> 
        self.step.genStep(" Check SP2 has NO VR6  %s route. " % self.vr6static_32)
        self.SP2_has_NO_THE_route(self.vr6static_32)

        self.step.genStep(" SP2 has %s route - VR6 direct interface. " % self.vra6_g7)
        self.SP2_has_THE_route(self.vra6g7_with_zero)

        self.step.genStep(" Check SP2 %s status is UP. " % self.vra6_g7)
        self.Remote_route_UP_in_SP2(self.vra6g7_with_zero)

        self.step.genStep(" SP2 has %s route. " % self.vra6g3_with_zero)
        self.SP2_has_THE_route(self.vra6g3_with_zero)

        self.step.genStep(" Check SP2 has %s and status is UP. " % self.vra6g3_with_zero)
        self.Remote_route_UP_in_SP2(self.vra6g3_with_zero)

        self.step.genStep(" SP2 has %s route. " % self.vra6g4_with_zero)
        self.SP2_has_THE_route(self.vra6g4_with_zero)

        self.step.genStep(" Check SP2 has %s and status is UP. " % self.vra6g4_with_zero)
        self.Remote_route_UP_in_SP2(self.vra6g4_with_zero)

        self.step.genStep(" SP2 has %s route. " % self.vra6g6_with_zero)
        self.SP2_has_THE_route(self.vra6g6_with_zero)

        self.step.genStep(" Check SP2 has %s and status is UP. " % self.vra6g6_with_zero)
        self.Remote_route_UP_in_SP2(self.vra6g6_with_zero)

        # check VR5 has <redacted-ip>(next hop <redacted-ip>) and all other routes
        self.VR5_has_the_route(self.vr6static_32)
        self.VR5_has_the_route(self.vra6g5_with_zero)
        self.VR5_has_the_route(self.vra6g7_with_zero)
        self.VR5_has_the_route(self.vra6g3_with_zero)
        self.VR5_has_the_route(self.vra6g4_with_zero)
        self.VR5_has_the_route(self.vra6g6_with_zero)

    def tearDown(self):
        # self.No_Shut_VR6g2()
        self.delete_Overlay()
        # self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        self.ospfc = ['no bgp neighbor %s ' % self.vra6_g5, 'no bgp neighbor %s ' % self.vra5_g3,
                      'no bgp neighbor %s ' % self.vr6lo0, 'no bgp as-path-advertise enable',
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

        vrc4 = ['config t', ('no ip route %s 255.255.255.0 %s') % (self.vr6lo0, self.vra6_g5), 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
