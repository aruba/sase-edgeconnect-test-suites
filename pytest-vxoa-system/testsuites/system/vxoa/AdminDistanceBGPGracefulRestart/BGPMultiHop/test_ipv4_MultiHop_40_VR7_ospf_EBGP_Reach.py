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
    pytest.mark.bmultiOspf1Cebgp,
    pytest.mark.mfirst,
    pytest.mark.systemtest_vxoa_bgp_multihop,
    pytest.mark.ospfMHopG_40tests,
    pytest.mark.Test_ipv4_Multihop_40_VR7_ospf_EBGP_Reach
]
class Test_ipv4_Multihop_40_VR7_ospf_EBGP_Reach(SystemVxoaBGPMultiHop, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            (" SP1 skips VR2, VR6 to have Ebgp with VR7, ospf running as igp. SP1 has mgmt route to VR7_G4 in order to have ibgp peer up. VR7 has route " + lab_credentials.get('ip_0019') + "/32 from VR4, VR7 redistribute " + lab_credentials.get('ip_0019') + "/32 to SP1.  "))
        self.step.genInfo(
            (" SP1 has ospf route to reach " + lab_credentials.get('ip_0019') + "/32 next hop. So SP1 has " + lab_credentials.get('ip_0019') + "/32 in subnet table and status is up."))

    def test_ipv4_Multihop_40_VR7_ospf_EBGP_Reach(self):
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
        self.VRs_delete_static(2, self.vr7static, ("255.255.255.255"))
        self.VRs_delete_static(2, self.vr7static2, ("255.255.255.255"))

        self.vr2cli = ["config t", ("ip route %s 255.255.255.255 %s") % (self.sp1_lan0, self.vra6_g5), "exit"]
        for x in self.vr2cli:
            self.r1 = self.vrs[2]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.r1)

        self.step.genStep(" Config ospf on SP1, VR6, VR2, VR7")
        self.ospf_SP_VR6_VR2_VR7()

        self.step.genStep(" Config ebgp between SP1 Lan0 and VR7 G4. ")
        self.isok = self.config_VR7_SP1Lan0_Ebgp_with_ospf()
        self.step.genInfo(" Value of self.isok : %s" % self.isok)

        for x in range(2):
            if self.isok != 1:
                self.step.genStep(" Hit the bug, bgp not established intermittently. ")
                self.ospfc = ['no bgp neighbor %s remote-as 2000 %s' % (self.vra7_g4, self.peer_type_keyword), 'bgp disable']
                self.sp1.config_SP_OSPF(self.ospfc)
                time.sleep(3)
                self.ospfc = ['bgp enable']
                self.sp1.config_SP_OSPF(self.ospfc)

                self.vr2cli = ["config t", "no router bgp 2000", "exit"]
                for x in self.vr2cli:
                    self.vrs[2]['vr_sess'].execute(x, timeout=180)

                self.step.genStep(" Config ebgp between SP1 Lan0 and VR7 G4. ")
                self.isok = self.config_VR7_SP1Lan0_Ebgp_with_ospf()
                self.step.genInfo(" Inside hitting the bug, Value of self.isok : %s" % self.isok)
            else:
                break

        if self.isok == 0:
            raise AssertionError(" == VR7 can not form ebgp with SP1. == ")

        self.step.genStep(" Config static route %s, %s in VR7, VR7 redistribute connected and static." % (
            self.vr7static_32, self.vr7static2_32))
        # self.VR7_redis_Connect_Static_to_SP1() #This is for ibgp VR7 ibgp SP1

        self.step.genInfo(" Config %s nexthop %s in VR7." % (self.vr7static2, self.vra6_g4))
        self.vr2cli = ["config t", ("ip route %s 255.255.255.255 %s") % (self.vr7static2, self.vra6_g4), "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.step.genInfo(" Config %s nexthop %s in VR7." % (self.vr7static, self.tga4_eth1))
        self.vr2cli = ["config t", ("ip route %s 255.255.255.255 %s") % (self.vr7static, self.tga4_eth1),
                       ("ip prefix-list 1117 permit " + lab_credentials.get('ip_0019') + "/32"), "route-map 1117", "match ip address prefix-list 1117",
                       "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", "router bgp 2000", "redistribute connect", "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.ver = self.get_SP_version()
        if self.ver != 1:
            time.sleep(30)
        else:
            pass

        self.step.genStep(" Check SP1 has %s, %s. " % (self.vr7static2, self.vr7static))
        self.step.genStep(" Check SP1 has %s route. " % self.vr7static2_32)
        self.SP1_has_THE_route(self.vr7static2_32)

        self.step.genStep(" Check SP1 has %s and status is UP. " % self.vr7static2_32)
        self.Remote_route_UP_in_SP1(self.vr7static2_32)

        self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vr7static2_32)
        self.Remote_route_nextHop_status_in_SP1(self.vr7static2_32, self.vra2_g2)

        self.step.genStep(" Check SP1 has %s route. " % self.vr7static_32)
        self.SP1_has_THE_route(self.vr7static_32)

        self.step.genStep(" Check SP1 has %s and status is UP. " % self.vr7static_32)
        self.Remote_route_UP_in_SP1(self.vr7static_32)

        self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vr7static_32)
        self.Remote_route_nextHop_status_in_SP1(self.vr7static_32, self.vra2_g2)

        self.step.genStep(" Check SP1 has %s route. " % self.vra7g6_with_zero)
        self.SP1_has_THE_route(self.vra7g6_with_zero)

        self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra7g6_with_zero)
        self.Remote_route_UP_in_SP1(self.vra7g6_with_zero)

        self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra7g6_with_zero)
        self.Remote_route_nextHop_status_in_SP1(self.vra7g6_with_zero, self.vra2_g2)

        self.step.genStep(" Check SP1 has %s route. " % self.vra7g7_with_zero)
        self.SP1_has_THE_route(self.vra7g6_with_zero)

        self.step.genStep(" Check SP1 has %s and status is UP. " % self.vra7g7_with_zero)
        self.Remote_route_UP_in_SP1(self.vra7g7_with_zero)

        self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vra7g7_with_zero)
        self.Remote_route_nextHop_status_in_SP1(self.vra7g7_with_zero, self.vra2_g2)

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

        self.cleanup_SP1_static_routes()

        vrc4 = ['config t', 'no router bgp 120', ('no ip route ' + lab_credentials.get('ip_0018') + ' 255.255.255.255'), 'no interface lo0']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router bgp 120', ('no ip route %s 255.255.255.255') % self.vr7static,
                ('no ip route %s 255.255.255.255') % self.vr7static2, 'no interface lo0']
        for x in vrc4:
            self.vrs[2]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1', ('no ip route %s 255.255.255.255') % self.sp1_lan0, 'exit']
        for x in vrc4:
            self.vrs[2]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no route-map 1117', 'no ip prefix-list 1117', 'exit']
        for x in vrc4:
            self.vrs[2]['vr_sess'].execute(x)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
