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
    pytest.mark.staticIBGP1000,
    pytest.mark.mfirst,
    pytest.mark.systemtest_vxoa_bgp_multihop,
    pytest.mark.ospfMHopG,
    pytest.mark.group_50and60,
    pytest.mark.Test_ipv4_Multihop_50_VR7_static_IBGP_redisStatic_Reach
]
class Test_ipv4_Multihop_50_VR7_static_IBGP_redisStatic_Reach(SystemVxoaBGPMultiHop, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(" SP1 skips VR2, VR6 to have EBGP with VR7, VR7, SP1, VR2, VR6 have static routes.  ")
        self.step.genInfo(
            (" VR7 redistributes " + lab_credentials.get('ip_0019') + " to SP1, SP1 needs to make tga4 which is " + lab_credentials.get('ip_0019') + " nexthop in ospf or config a static route to it."))

    def test_ipv4_Multihop_50_VR7_static_IBGP_redisStatic_Reach(self):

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

        self.step.genStep(" Config loopback in VR7")
        self.ospf6 = ["config t", "inter loopback 0", ("ip address %s 255.255.255.255") % self.vr7lo0, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[2]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genStep(" Config loopback in SP1.")
        self.ospfc = [('interface lo0 virtual loopback ipaddress %s netmask 255.255.255.255') % self.sp1lo0]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" SP1 config mgmt route to reach VR7 lo0.")
        self.ospfc = ['ip route %s /32 %s lan0 ' % (self.vr7lo0, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" SP1 config static route to reach VR2 G4, VR6 G4")
        self.ospfc = ['subnet %s nexthop %s' % (self.vra2g4_zero, self.vra2_g2),
                      'subnet %s nexthop %s' % (self.vra6g4_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" VR6 config static route to SP1 loopback, SP1 lan0, VR6 G5 .")
        self.ospf6 = ["config t", ("ip route %s 255.255.255.255 %s") % (self.sp1lo0, self.vra2_g4),
                      ("ip route %s 255.255.255.255 %s") % (self.vr7lo0, self.vra7_g4),
                      ("ip route %s 255.255.255.0 %s") % (self.vra2g2_zero, self.vra6_g4), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[0]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genStep(" VR7 config static route to SP1 loopback, SP1 lan0, VR6 G5 .")
        self.ospf6 = ["config t", ("ip route %s 255.255.255.255 %s") % (self.sp1lo0, self.vra6_g4),
                      ("ip route %s 255.255.255.255 %s") % (self.vra6g5_zero, self.vra6_g4),
                      ("ip route %s 255.255.255.0 %s") % (self.vra2g2_zero, self.vra6_g4), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[2]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genStep(" VR2 config static route to SP1 loopback, VR7 G4, VR7 loopback .")
        self.ospf6 = ["config t", ("ip route %s 255.255.255.255 %s") % (self.sp1lo0, self.sp1_lan0),
                      ("ip route %s 255.255.255.255 %s") % (self.vr7lo0, self.vra6_g5),
                      ("ip route %s 255.255.255.0 %s") % (self.vra7g4_zero, self.vra6_g5), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[1]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genStep(" VR2 config static route to SP1 loopback, VR7 G4, VR7 loopback .")
        self.ospf6 = ["config t", ("ip route %s 255.255.255.255 %s") % (self.sp1lo0, self.sp1_lan0),
                      ("ip route %s 255.255.255.255 %s") % (self.vr7lo0, self.vra7_g4),
                      ("ip route %s 255.255.255.0 %s") % (self.vra7g4_zero, self.vra6_g5), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[1]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genStep(" IBGP between SP1 and VR7. ")
        self.vr2cli = ["config t", "router bgp 120", "bgp router-id %s" % self.vra7routerid,
                       "neighbor %s remote-as 120" % self.sp1lo0, "neigh %s update-source loopback 0" % self.sp1lo0,
                       "neighbor %s soft-reconfiguration inbound" % self.sp1lo0,
                       "neighbor %s ebgp-multihop 10" % self.sp1lo0, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.ospfc = ['bgp asn 120',
                      'bgp neighbor %s remote-as 120 %s' % (self.vr7lo0, self.peer_type_keyword), 'bgp enable']
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vr7lo0)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vr7lo0, 0)

        self.step.genStep("Verify SP1 loopback 0, VRA7 loopback 0 IBGP is established ")
        self.ospfc = ['show bgp neighbor']
        self.flag1 = 0
        for y in range(20):
            if self.flag1 == 0:
                time.sleep(10)
                oput1 = self.spsessions[0].execute('show bgp neighbor')
                self.step.genInfo(" ========================== ")
                self.step.genInfo(json.dumps(oput1, indent=4))
                self.step.genInfo(" ========================== ")
                self.oput2 = oput1.split("\n")
                self.step.genInfo(json.dumps(self.oput2, indent=4))
                for x in self.oput2:
                    m = re.search(r'%s' % self.vr7lo0, x)
                    if m != None:
                        m1 = re.search(r'Established', x)
                        if m1 != None:
                            self.step.genInfo(" bgp established ")
                            self.flag1 = 1
            else:
                break
        if self.flag1 == 0:
            self.step.genInfo(" bgp not establish. ")
            raise AssertionError(" bgp not establish. ")

        self.step.genStep(" VR7 redistribute static. ")
        self.vr2cli = ["config t", ("ip route %s 255.255.255.255 %s") % (self.vr7static, self.tga4_eth1),
                       ("ip route %s 255.255.255.255 %s") % (self.vr7static2, self.vra6_g4), "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", "router bgp 120", "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.step.genStep(" Check SP1 has %s, %s. " % (self.vr7static2, self.vr7static))
        self.step.genStep(" Check SP1 has %s route. " % self.vr7static2_32)
        self.SP1_has_THE_route(self.vr7static2_32)

        self.step.genStep(" Check SP1 has %s and status is UP. " % self.vr7static2_32)
        self.Remote_route_UP_in_SP1(self.vr7static2_32)

        self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vr7static2_32)
        self.Remote_route_nextHop_status_in_SP1(self.vr7static2_32, self.vra2_g2)

        self.step.genStep(" Check SP1 has %s route. " % self.vr7static_32)
        self.SP1_has_THE_route(self.vr7static_32)

        self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0019') + "/32 and status is UP. "))
        self.Remote_route_UP_in_SP1(self.vr7static_32)

        self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0019') + "/32 has correct next hop resolved. "))
        self.Remote_route_nextHop_status_in_SP1(self.vr7static_32, self.vra2_g2)

    def tearDown(self):
        # self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        self.cleanup_SP1_bgpConfig()
        self.ospfc = ['no bgp neighbor %s ' % self.vr7lo0, 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /32 %s' % (self.vr7lo0, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no subnet %s nexthop %s' % (self.tga4Eth1_with_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.cleanup_SP1_static_routes()

        vrc4 = ['config t', 'no router bgp 20', ('no ip route %s 255.255.255.0') % self.vr7static,
                ('no ip route %s 255.255.255.0') % self.vr7static2, ('no ip route %s 255.255.255.255') % self.sp1lo0,
                'no interface lo0', ('no ip route %s 255.255.255.0') % self.vra2g2_zero,
                ('no ip route %s 255.255.255.0') % self.vra2g4_zero, 'exit']
        for x in vrc4:
            self.vrs[2]['vr_sess'].execute(x)

        vrc4 = ['config t', ('no ip route %s 255.255.255.255 %s') % (self.sp1lo0, self.vra2_g4),
                ('no ip route %s 255.255.255.255 %s') % (self.vr7lo0, self.vra7_g4),
                ('no ip route %s 255.255.255.0') % self.vra2g2_zero,
                ('no ip route %s 255.255.255.0') % self.tga4Eth1_with_zero, 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', ('no ip route %s 255.255.255.255 %s') % (self.sp1lo0, self.sp1_lan0),
                ('no ip route %s 255.255.255.255 %s') % (self.vr7lo0, self.vra2_g4),
                ('no ip route %s 255.255.255.0') % self.vra6g4_zero,
                ('no ip route %s 255.255.255.0') % self.tga4Eth1_with_zero, 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
