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
    pytest.mark.mhebgp2C,
    pytest.mark.mfirst,
    pytest.mark.systemtest_vxoa_bgp_multihop,
    pytest.mark.ebgpMHG,
    pytest.mark.group_50and60
]
class Test_ipv4_Multihop_50_VR7_Loopback_EBGP_redisConnStatic_Reach(SystemVxoaBGPMultiHop, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            " SP1 skips VR2, VR6 to have EBGP with VR7 by using loopback, VR7, SP1, VR2, VR6 all participating ospf.")
        self.step.genInfo(
            (" VR7 redistributes " + lab_credentials.get('ip_0019') + " to SP1, SP1 has " + lab_credentials.get('ip_0019') + " UP because ebgp VR7 use the peer ip address as nexthop. "))
        self.step.genInfo(" VR7 also redistributes connected. ")

    def test_ipv4_Multihop_50_VR7_Loopback_EBGP_redisConnStatic_Reach(self):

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

        self.step.genStep(" Clean up VR7 static routes. ")
        self.VRs_delete_static(2, self.sp1lo0, ("255.255.255.255"))

        self.step.genStep(" Config loopback VR7 and loopback SP1")
        self.config_loopback_VR7_SP1()

        self.step.genStep(" Config ospf on SP1, VR6, VR2, VR7")
        # self.ospf_SP_VR6_VR2_VR7_LpBack()
        self.ospf_SP_VR6_VR2_VR7()

        self.VR7_ospf_Loopback_40()

        self.step.genStep(" Config %s in VR7 ospf. " % self.vr7lo0)
        self.ospfvr7 = ["config t", "router ospf 1", ("network %s 0.0.0.0 area 0.0.0.0") % self.vr7lo0, "exit", "exit"]
        for x in self.ospfvr7:
            self.out1 = self.vrs[2]['vr_sess'].execute(x)

        self.ospfc = ["ospf redistribute local"]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Config ibgp between SP1 Lan0 and VR6 G5. ")
        self.isok100 = self.config_VR7_SP1Lan0_EBGP_with_ospf_Loopback()

        if self.isok100 == 0:
            self.step.genInfo(" value of self.isok100 : %s " % self.isok100)
            self.step.genStep(" Hitting the bug bgp not establish. ")
            for x in range(2):
                time.sleep(5)
                self.isok2 = self.deleteConfig_reconfig_Loopback_EBGP()
                if self.isok2 == 1:
                    break
            if self.isok2 == 0:
                raise AssertionError(" BGP is still not established after delete config and reconfig 2 times. ")

        else:
            self.step.genInfo(" value of self.isok100 : %s , bgp is established." % self.isok100)

        self.config_VR7_redis_connect_static()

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

    def tearDown(self):
        # self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        self.cleanup_SP1_bgpConfig()
        self.ospfc = ['no bgp neighbor %s ' % self.vra7_g4, 'no bgp neighbor %s ' % self.vr7lo0,
                      'no bgp as-path-advertise enable', 'no bgp graceful-restart enable', 'no bgp asn 120',
                      'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ospf interface lan0', 'ospf disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no subnet %s nexthop %s' % (self.tga4Eth1_with_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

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
