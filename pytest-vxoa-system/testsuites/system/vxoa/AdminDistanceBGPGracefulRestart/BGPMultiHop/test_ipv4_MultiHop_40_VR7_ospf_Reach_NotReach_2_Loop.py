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
    pytest.mark.ospfGPB,
    pytest.mark.bmultiOspf103,
    pytest.mark.mfirst,
    pytest.mark.systemtest_vxoa_bgp_multihop,
    pytest.mark.ospfMHopG,
    pytest.mark.group_40tests
]
class Test_ipv4_Multihop_40_VR7_ospf_Reach_NotReach_2_Loop(SystemVxoaBGPMultiHop, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            (" SP1 skips VR2, VR6 to have ibgp with VR7, ospf running as igp. SP1 has mgmt route to VR7_G4 in order to have ibgp peer up. VR7 has static route " + lab_credentials.get('ip_0019') + "/32, VR7 redistribute " + lab_credentials.get('ip_0019') + "/32 to SP1.  "))
        self.step.genInfo(
            (" SP1 has ospf route and static route to reach " + lab_credentials.get('ip_0019') + "/32 next hop. So SP1 has " + lab_credentials.get('ip_0019') + "/32 in subnet table and status is up."))
        self.step.genInfo((" SP1 delete static route, " + lab_credentials.get('ip_0019') + " still stay up. SP1 delete ospf route, " + lab_credentials.get('ip_0019') + " down."))
        self.step.genInfo(" Make it a loop.")

    def test_ipv4_Multihop_40_VR7_ospf_Reach_NotReach_2_Loop(self):

        self.step.genInfo(" Cleanup bgp config, cleanup static route in SP1. ")
        self.cleanup_SP1_bgpConfig()
        self.cleanup_SP1_static_routes()

        self.BGPMultiHop_VR6_VR2_VR7()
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

        self.step.genStep(" Config ospf on SP1, VR6, VR2, VR7")
        self.ospf_SP_VR6_VR2_VR7()

        self.step.genStep(" Config ibgp between SP1 Lan0 and VR7 G4. ")
        self.isok = self.config_VR7_SP1Lan0_ibgp_with_ospf()

        if self.isok == 0:
            self.step.genInfo(" value of self.isok : %s " % self.isok)
            self.step.genStep(" Hitting the bug bgp not establish. ")
            for x in range(2):
                time.sleep(5)
                self.isok2 = self.deleteConfig_reconfig()
                if self.isok2 == 1:
                    break
            if self.isok2 == 0:
                raise AssertionError(" BGP is still not established after delete config and reconfig 2 times. ")

        else:
            self.step.genInfo(" value of self.isok : %s , bgp is established." % self.isok)

        self.step.genStep(" Config static route %s, %s in VR7, VR7 redistribute connected and static." % (
        self.vr7static_32, self.vr7static2_32))
        self.VR7_redis_Connect_Static_to_SP1()

        for self.x1 in range(5):
            self.step.genInfo(" *********************** Loop Number: %s starts ************************" % self.x1)

            self.step.genStep(" Check SP1 has %s VR7 route. " % self.vr7static_32)
            self.SP1_has_THE_route(self.vr7static_32)

            self.step.genStep(" Check SP1 has %s and status is DOWN. " % self.vr7static_32)
            self.Remote_route_DOWN_in_SP1(self.vr7static_32)

            self.step.genStep(" Check SP1 has %s VR7 route. " % self.vr7static2_32)
            self.SP1_has_THE_route(self.vr7static2_32)

            self.step.genStep((" Check SP1 has %s and status is UP. ---put " + lab_credentials.get('ip_0032')) % self.vr7static2_32)
            self.Remote_route_UP_in_SP1(self.vr7static2_32)

            self.vrs[0]['vr_sess'].execute("show arp", timeout=180)
            self.vrs[1]['vr_sess'].execute("show arp", timeout=180)
            self.vrs[2]['vr_sess'].execute("show arp", timeout=180)

            # Add VR7 tga4Eth1_with_zero in ospf
            self.vr2cli = ["config t", "router ospf 1", ("network %s 0.0.0.255 area 0.0.0.0") % self.tga4_eth1_zero,
                           "exit", "exit"]
            for x in self.vr2cli:
                self.vrs[2]['vr_sess'].execute(x, timeout=180)

            time.sleep(3)

            self.step.genStep(" Check SP1 has %s route. " % self.vr7static_32)
            self.SP1_has_THE_route(self.vr7static_32)

            self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0019') + "/32 and status is UP. "))
            self.Remote_route_UP_in_SP1(self.vr7static_32)

            self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0019') + "/32 has correct next hop resolved. "))
            self.Remote_route_nextHop_status_in_SP1(self.vr7static_32, self.vra2_g2)

            self.step.genStep(" Check SP1 has %s route. " % self.vr7static2_32)
            self.SP1_has_THE_route(self.vr7static2_32)

            self.step.genStep(" Check SP1 has %s and status is UP. " % self.vr7static2_32)
            self.Remote_route_UP_in_SP1(self.vr7static2_32)

            self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vr7static2_32)
            self.Remote_route_nextHop_status_in_SP1(self.vr7static2_32, self.vra2_g2)

            self.step.genStep(" Check SP1 has %s route. " % self.vra7g6_with_zero)
            self.SP1_has_THE_route(self.vra7g6_with_zero)

            self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra7g6_with_zero)
            self.Remote_route_UP_in_SP1(self.vra7g6_with_zero)

            self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra7g6_with_zero)
            self.Remote_route_nextHop_status_in_SP1(self.vra7g6_with_zero, self.vra2_g2)

            self.step.genStep(" Check SP1 has %s route. " % self.vra7g5_with_zero)
            self.SP1_has_THE_route(self.vra7g5_with_zero)

            self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra7g5_with_zero)
            self.Remote_route_UP_in_SP1(self.vra7g5_with_zero)

            self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra7g5_with_zero)
            self.Remote_route_nextHop_status_in_SP1(self.vra7g5_with_zero, self.vra2_g2)

            self.step.genStep(" Check SP1 has %s route. " % self.vra7g3_with_zero)
            self.SP1_has_THE_route(self.vra7g3_with_zero)

            self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra7g3_with_zero)
            self.Remote_route_UP_in_SP1(self.vra7g3_with_zero)

            self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra7g3_with_zero)
            self.Remote_route_nextHop_status_in_SP1(self.vra7g3_with_zero, self.vra2_g2)

            self.vrs[0]['vr_sess'].execute("show arp", timeout=180)
            self.vrs[1]['vr_sess'].execute("show arp", timeout=180)
            self.vrs[2]['vr_sess'].execute("show arp", timeout=180)

            # SP1 config static route to reach <redacted-ip> nexthop 10.21.83/24
            self.step.genStep((" Config SP1 has static route to reach the " + lab_credentials.get('ip_0019') + " route next hop. "))
            self.config_SP1_staticRoute_toReach_rouet_nexthop(self.tga4Eth1_with_zero, self.vra2_g2)

            self.step.genStep(" Check SP1 has %s route. " % self.vr7static_32)
            self.SP1_has_THE_route(self.vr7static_32)

            self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0019') + "/32 and status is UP. "))
            self.Remote_route_UP_in_SP1(self.vr7static_32)

            self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0019') + "/32 has correct next hop resolved. "))
            self.Remote_route_nextHop_status_in_SP1(self.vr7static_32, self.vra2_g2)

            self.step.genStep(" Check SP1 has %s route. " % self.vr7static2_32)
            self.SP1_has_THE_route(self.vr7static2_32)

            self.step.genStep(" Check SP1 has %s and status is UP. " % self.vr7static2_32)
            self.Remote_route_UP_in_SP1(self.vr7static2_32)

            self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vr7static2_32)
            self.Remote_route_nextHop_status_in_SP1(self.vr7static2_32, self.vra2_g2)

            self.step.genStep(" Check SP1 has %s route. " % self.vra7g6_with_zero)
            self.SP1_has_THE_route(self.vra7g6_with_zero)

            self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra7g6_with_zero)
            self.Remote_route_UP_in_SP1(self.vra7g6_with_zero)

            self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra7g6_with_zero)
            self.Remote_route_nextHop_status_in_SP1(self.vra7g6_with_zero, self.vra2_g2)

            self.step.genStep(" Check SP1 has %s route. " % self.vra7g5_with_zero)
            self.SP1_has_THE_route(self.vra7g5_with_zero)

            self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra7g5_with_zero)
            self.Remote_route_UP_in_SP1(self.vra7g5_with_zero)

            self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra7g5_with_zero)
            self.Remote_route_nextHop_status_in_SP1(self.vra7g5_with_zero, self.vra2_g2)

            self.step.genStep(" Check SP1 has %s route. " % self.vra7g3_with_zero)
            self.SP1_has_THE_route(self.vra7g3_with_zero)

            self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra7g3_with_zero)
            self.Remote_route_UP_in_SP1(self.vra7g3_with_zero)

            self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra7g3_with_zero)
            self.Remote_route_nextHop_status_in_SP1(self.vra7g3_with_zero, self.vra2_g2)

            self.vrs[0]['vr_sess'].execute("show arp", timeout=180)
            self.vrs[1]['vr_sess'].execute("show arp", timeout=180)
            self.vrs[2]['vr_sess'].execute("show arp", timeout=180)

            # Delete <redacted-ip> nexthop 10.21.83/24 from static route
            self.ospfc = ['no subnet %s nexthop %s' % (self.tga4Eth1_with_zero, self.vra2_g2)]
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genStep(" Check SP1 has %s route. " % self.vr7static_32)
            self.SP1_has_THE_route(self.vr7static_32)

            self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0019') + "/32 and status is UP. "))
            self.Remote_route_UP_in_SP1(self.vr7static_32)

            self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0019') + "/32 has correct next hop resolved. "))
            self.Remote_route_nextHop_status_in_SP1(self.vr7static_32, self.vra2_g2)

            self.step.genStep(" Check SP1 has %s route. " % self.vr7static2_32)
            self.SP1_has_THE_route(self.vr7static2_32)

            self.step.genStep(" Check SP1 has %s and status is UP. " % self.vr7static2_32)
            self.Remote_route_UP_in_SP1(self.vr7static2_32)

            self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vr7static2_32)
            self.Remote_route_nextHop_status_in_SP1(self.vr7static2_32, self.vra2_g2)

            self.step.genStep(" Check SP1 has %s route. " % self.vra7g6_with_zero)
            self.SP1_has_THE_route(self.vra7g6_with_zero)

            self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra7g6_with_zero)
            self.Remote_route_UP_in_SP1(self.vra7g6_with_zero)

            self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra7g6_with_zero)
            self.Remote_route_nextHop_status_in_SP1(self.vra7g6_with_zero, self.vra2_g2)

            self.step.genStep(" Check SP1 has %s route. " % self.vra7g5_with_zero)
            self.SP1_has_THE_route(self.vra7g5_with_zero)

            self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra7g5_with_zero)
            self.Remote_route_UP_in_SP1(self.vra7g5_with_zero)

            self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra7g5_with_zero)
            self.Remote_route_nextHop_status_in_SP1(self.vra7g5_with_zero, self.vra2_g2)

            self.vrs[0]['vr_sess'].execute("show arp", timeout=180)
            self.vrs[1]['vr_sess'].execute("show arp", timeout=180)
            self.vrs[2]['vr_sess'].execute("show arp", timeout=180)

            self.step.genStep(" Check SP1 has %s route. " % self.vra7g3_with_zero)
            self.SP1_has_THE_route(self.vra7g3_with_zero)

            self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra7g3_with_zero)
            self.Remote_route_UP_in_SP1(self.vra7g3_with_zero)

            self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra7g3_with_zero)
            self.Remote_route_nextHop_status_in_SP1(self.vra7g3_with_zero, self.vra2_g2)

            # Delete <redacted-ip> nexthop 10.21.83/24 from ospf 
            self.vr2cli = ["config t", "router ospf 1", ("no network %s 0.0.0.255 area 0.0.0.0") % self.tga4_eth1_zero,
                           "exit", "exit"]
            for x in self.vr2cli:
                self.vrs[2]['vr_sess'].execute(x, timeout=180)

            self.step.genStep(" Check SP1 has %s VR7 route. " % self.vr7static_32)
            self.SP1_has_THE_route(self.vr7static_32)

            self.step.genStep(" Check SP1 has %s and status is DOWN. " % self.vr7static_32)
            self.Remote_route_DOWN_in_SP1(self.vr7static_32)

            self.step.genStep(" Check SP1 has %s VR7 route. " % self.vr7static2_32)
            self.SP1_has_THE_route(self.vr7static2_32)

            self.step.genStep((" Check SP1 has %s and status is UP. ---put " + lab_credentials.get('ip_0032')) % self.vr7static2_32)
            self.Remote_route_UP_in_SP1(self.vr7static2_32)

            self.vrs[0]['vr_sess'].execute("show arp", timeout=180)
            self.vrs[1]['vr_sess'].execute("show arp", timeout=180)
            self.vrs[2]['vr_sess'].execute("show arp", timeout=180)

            self.step.genStep(" Check SP1 has %s route. " % self.vra7g6_with_zero)
            self.SP1_has_THE_route(self.vra7g6_with_zero)

            self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra7g6_with_zero)
            self.Remote_route_UP_in_SP1(self.vra7g6_with_zero)

            self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra7g6_with_zero)
            self.Remote_route_nextHop_status_in_SP1(self.vra7g6_with_zero, self.vra2_g2)

            self.step.genStep(" Check SP1 has %s route. " % self.vra7g5_with_zero)
            self.SP1_has_THE_route(self.vra7g5_with_zero)

            self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra7g5_with_zero)
            self.Remote_route_UP_in_SP1(self.vra7g5_with_zero)

            self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra7g5_with_zero)
            self.Remote_route_nextHop_status_in_SP1(self.vra7g5_with_zero, self.vra2_g2)

            self.vrs[0]['vr_sess'].execute("show arp", timeout=180)
            self.vrs[1]['vr_sess'].execute("show arp", timeout=180)
            self.vrs[2]['vr_sess'].execute("show arp", timeout=180)

            self.step.genStep(" Check SP1 has %s route. " % self.vra7g3_with_zero)
            self.SP1_has_THE_route(self.vra7g3_with_zero)

            self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra7g3_with_zero)
            self.Remote_route_UP_in_SP1(self.vra7g3_with_zero)

            self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra7g3_with_zero)
            self.Remote_route_nextHop_status_in_SP1(self.vra7g3_with_zero, self.vra2_g2)

            self.step.genInfo(" *********************** Loop Number: %s ends ************************" % self.x1)

    def tearDown(self):
        self.cleanup_SP1_bgpConfig()
        # self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        self.ospfc = ['no bgp neighbor %s ' % self.vra7_g4, 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ospf interface lan0', 'ospf disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no subnet %s nexthop %s' % (self.tga4Eth1_with_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        vrc4 = ['config t', 'no router bgp 120', ('no ip route ' + lab_credentials.get('ip_0018') + ' 255.255.255.255'), 'no interface lo0']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router bgp 120', ('no ip route ' + lab_credentials.get('ip_0019') + ' 255.255.255.255'), 'no interface lo0']
        for x in vrc4:
            self.vrs[2]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1', 'exit']
        for x in vrc4:
            self.vrs[2]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no route-map 1117', 'no ip prefix-list 1117', 'exit']
        for x in vrc4:
            self.vrs[2]['vr_sess'].execute(x)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
