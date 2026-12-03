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
    pytest.mark.loopbackdeleteMgmt2,
    pytest.mark.mfirst,
    pytest.mark.systemtest_vxoa_bgp_multihop,
    pytest.mark.loopbackO,
    pytest.mark.Test_ipv4_Multihop_30_VR6_Loopback_redisConnectStatic_deleteMgmtRoute_addback
]
class Test_ipv4_Multihop_30_VR6_Loopback_redisConnectStatic_deleteMgmtRoute_addback(SystemVxoaBGPMultiHop,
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
            (" SP1 skips VR2 to have ibgp with VR6 by using loopback, SP1 has management route to reach VR6 loopback " + lab_credentials.get('ip_3083') + "/32, VR6 has static route to reach SP1 loopback 198.1.1.1."))
        self.step.genInfo(
            (" VR6 redistributes " + lab_credentials.get('ip_0018') + " to SP1, SP1 config static route to reach " + lab_credentials.get('ip_0018') + " NH, SP1 has " + lab_credentials.get('ip_0018') + " UP because SP1 can reach " + lab_credentials.get('ip_0018') + " nexthop. "))
        self.step.genInfo(
            " SP1 delete mgmt route, SP1 no routes and withdraw routes from SP2. Add mgmt route back in SP1, SP1 has all the routes and subnet share SP2.")

    def test_ipv4_Multihop_30_VR6_Loopback_redisConnectStatic_deleteMgmtRoute_addback(self):

        self.step.genStep(" Build overlay between SP1 and SP2. ")
        self.BuildOverlay()

        self.step.genInfo(" Cleanup bgp config, cleanup static route in SP1. ")
        self.cleanup_SP1_bgpConfig()
        self.cleanup_SP1_static_routes()

        self.Config_SP1_lo0()

        self.BGPMultiHop_VR6_VR2()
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

        self.step.genStep(" SP1 enable bgp to remote SP. ")
        if not self.beyond_821x:
            self.ospfc = ['system auto-subnet bgp-redistribute enable']
        else:
            self.ospfc = ['rtmap custom_rtmap_to_subsh 20 set setstr action:permit']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" SP2 has NO %s route. " % self.vr6static_32)
        self.SP2_has_THE_route(self.vr6static_32)

        self.step.genStep(" Check SP2 %s status is UP. " % self.vr6static_32)
        self.Remote_route_UP_in_SP2(self.vr6static_32)

        self.step.genStep(" SP2 has %s route - VR6 direct interface. " % self.vra6_g7)
        self.SP2_has_THE_route(self.vra6g7_with_zero)

        self.step.genStep(" Check SP2 %s status is UP. " % self.vra6_g7)
        self.Remote_route_UP_in_SP2(self.vra6g7_with_zero)

        rt6 = self.out1 = self.vrs[0]['vr_sess'].execute('show arp')
        rt6 = self.out1 = self.vrs[1]['vr_sess'].execute('show arp')

        self.step.genStep(" SP2 has %s route. " % self.vra6g4_with_zero)
        self.SP2_has_THE_route(self.vra6g4_with_zero)

        self.step.genStep(" Check SP2 has %s and status is UP. " % self.vra6g4_with_zero)
        self.Remote_route_UP_in_SP2(self.vra6g4_with_zero)

        self.step.genStep(" SP2 has %s route. " % self.vra6g6_with_zero)
        self.SP2_has_THE_route(self.vra6g6_with_zero)

        self.step.genStep(" Check SP2 has %s and status is UP. " % self.vra6g6_with_zero)
        self.Remote_route_UP_in_SP2(self.vra6g6_with_zero)

        self.step.genStep(" SP1 delete mgmt route, ibgp peer down. ")
        self.ospfc = ['no ip route %s /32 %s' % (self.vr6lo0, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        # Delete mgmt route, bgp should not establish
        self.step.genStep("Wait until the ibgp peer state to be: Connect")
        ibgp_state_changed = 0
        applianceCliToShell(self.spsessions[0])
        for num in range(1, 21):
            ret_ss = self.spsessions[0].execute("sc sh bgp neighbors | grep '%s' | grep Connect | wc -l" % self.vr6lo0)
            if int(ret_ss) == 1:
                ibgp_state_changed = 1
                break
            else:
                time.sleep(10)
        applianceShellToCli(self.spsessions[0])
        self.step.genInfo("ibgp_state_changed: %s" % ibgp_state_changed)

        self.step.genStep(" Check SP1 has NO VR6  %s route. " % self.vr6static_32)
        self.SP1_has_NO_THE_route(self.vr6static_32)

        self.step.genStep(" Check SP1 has NO %s route. " % self.vra6g7_with_zero)
        self.SP1_has_NO_THE_route(self.vra6g7_with_zero)

        self.step.genStep(" Check SP1 has NO %s route. " % self.vra6g4_with_zero)
        self.SP1_has_NO_THE_route(self.vra6g4_with_zero)

        self.step.genStep(" Check SP1 has NO %s route. " % self.vra6g6_with_zero)
        self.SP1_has_NO_THE_route(self.vra6g6_with_zero)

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

        self.step.genStep(" Config management routes in SP1 in order to reach VR6 loopback interface. ")
        self.config_SP1_mgmtRoute_to_VR6Loopback()

        # Sleep 60 seconds may not enough, the better way is try to wait until the ibgp state has been changed.
        # time.sleep(60)
        self.step.genStep("Wait until the ibgp peer state to be: Established")
        ibgp_state_changed = 0
        applianceCliToShell(self.spsessions[0])
        for num in range(1, 21):
            ret_ss = self.spsessions[0].execute(
                "sc sh bgp neighbors | grep '%s' | grep Established | wc -l" % self.vr6lo0)
            if int(ret_ss) == 1:
                ibgp_state_changed = 1
                break
            else:
                time.sleep(10)
        applianceShellToCli(self.spsessions[0])
        self.step.genInfo("ibgp_state_changed: %s" % ibgp_state_changed)

        self.step.genStep(" Check SP1 has %s route - direct connect interface. " % self.vra6g7_with_zero)
        self.SP1_has_THE_route(self.vra6g7_with_zero)

        self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra6g7_with_zero)
        self.Remote_route_UP_in_SP1(self.vra6g7_with_zero)

        self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra6g7_with_zero)
        self.Remote_route_nextHop_status_in_SP1(self.vra6g7_with_zero, self.vra2_g2)

        self.step.genStep(" Check SP1 has %s route - the interface ibgp peer with. " % self.vra6g5_with_zero)
        self.LpBack_find_route_in_SP1(self.vra6g5_with_zero)

        self.step.genStep(" Check SP1 has %s route - direct connect interface. " % self.vra6g3_with_zero)
        self.SP1_has_THE_route(self.vra6g3_with_zero)

        self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra6g3_with_zero)
        self.Remote_route_UP_in_SP1(self.vra6g3_with_zero)

        self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra6g3_with_zero)
        self.Remote_route_nextHop_status_in_SP1(self.vra6g3_with_zero, self.vra2_g2)

        rt6 = self.out1 = self.vrs[0]['vr_sess'].execute('show arp')
        rt6 = self.out1 = self.vrs[1]['vr_sess'].execute('show arp')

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

        self.step.genStep(" SP2 has %s route - VR6 direct interface. " % self.vra6_g7)
        self.SP2_has_THE_route(self.vra6g7_with_zero)

        self.step.genStep(" Check SP2 %s status is UP. " % self.vra6_g7)
        self.Remote_route_UP_in_SP2(self.vra6g7_with_zero)

        rt6 = self.out1 = self.vrs[0]['vr_sess'].execute('show arp')
        rt6 = self.out1 = self.vrs[1]['vr_sess'].execute('show arp')

        self.step.genStep(" SP2 has %s route. " % self.vra6g4_with_zero)
        self.SP2_has_THE_route(self.vra6g4_with_zero)

        self.step.genStep(" Check SP2 has %s and status is UP. " % self.vra6g4_with_zero)
        self.Remote_route_UP_in_SP2(self.vra6g4_with_zero)

        self.step.genStep(" SP2 has %s route. " % self.vra6g6_with_zero)
        self.SP2_has_THE_route(self.vra6g6_with_zero)

        self.step.genStep(" Check SP2 has %s and status is UP. " % self.vra6g6_with_zero)
        self.Remote_route_UP_in_SP2(self.vra6g6_with_zero)

    def tearDown(self):
        self.No_Shut_VR6g2()
        self.delete_Overlay()
        # self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        self.cleanup_SP1_bgpConfig()
        self.ospfc = ['no bgp neighbor %s ' % self.vr6lo0, 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /32 %s' % (self.vr6lo0, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no subnet %s nexthop %s' % (self.tga3Eth1_with_32, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no interface lo0 virtual loopback']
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
