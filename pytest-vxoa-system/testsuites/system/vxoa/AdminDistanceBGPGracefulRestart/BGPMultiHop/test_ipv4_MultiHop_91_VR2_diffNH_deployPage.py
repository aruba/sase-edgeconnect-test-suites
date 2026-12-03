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
    pytest.mark.diffNH1,
    pytest.mark.mfirst,
    pytest.mark.systemtest_vxoa_bgp_multihop,
    pytest.mark.ospfMHopG,
    pytest.mark.regBMH1
]
class Test_ipv4_Multihop_91_VR2_diffNH_deployPage(SystemVxoaBGPMultiHop, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            (" SP1 skips VR6 and ibgp VR2, ospf running as igp. VR7 redistribute " + lab_credentials.get('ip_0014') + "/32, " + lab_credentials.get('ip_0027') + "/32 to SP1.  "))
        self.step.genInfo(
            (" SP1 has ospf route to reach " + lab_credentials.get('ip_0019') + "/32 next hop. So SP1 has " + lab_credentials.get('ip_0014') + "/32, " + lab_credentials.get('ip_0027') + "/32 in subnet table and status is up."))

    def test_ipv4_Multihop_91_VR2_diffNH_deployPage(self):
        # self.No_Shut_VR6g2()
        self.step.genInfo(" Cleanup bgp config, cleanup static route in SP1. ")
        self.cleanup_SP1_bgpConfig()
        self.cleanup_SP1_static_routes()

        self.BGPMultiHop_VR6_VR2()
        self.SP1_diffNH_60()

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

        self.step.genStep(" Config ospf on SP1, VR6, VR7")
        self.ospf_SP_VR6_VR2()

        self.step.genStep(" Config ibgp between SP1 Lan2 and VR7 G4. ")
        self.isok = self.config_VR2_SP1Lan2_ibgp_with_ospf()

        self.vr2cli = ["config t", "router bgp 120", "bgp router-id %s" % self.vra2routerid,
                       "neighbor %s remote-as 120" % self.sp1_lan2,
                       "neighbor %s soft-reconfiguration inbound" % self.sp1_lan2, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)

        self.ospfc = [
            'bgp asn 120',
            'bgp neighbor %s remote-as 120 %s' % (self.vra2_g4, self.peer_type_keyword),
            'bgp enable'
        ]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vra2_g4, 0)

        self.step.genStep("Verify SP1 Lan2, VRA2 iBGP is established ")
        bgpupOK = self.sp1.verifyBGPPeerState(self.vra2_g4)
        if bgpupOK == 1:
            self.step.genInfo(' == SP1 Lan2 ibgp with VRA2 is UP.')
        else:
            self.step.genInfo('== SP1 Lan2 ibgp with VRA2 is NOT up. ==')

        if self.isok == 0:
            self.step.genInfo(" value of self.isok : %s " % self.isok)
            self.step.genStep(" Hitting the bug bgp not establish. ")
            for x in range(2):
                time.sleep(5)
                self.isok2 = self.deleteConfig_reconfig_VR2()
                self.step.genInfo(" ** Value of self.isok2 : %s ** " % self.isok2)
                if self.isok2 == 1:
                    break
            if self.isok2 == 0:
                raise AssertionError(" BGP is still not established after delete config and reconfig 2 times. ")

        else:
            self.step.genInfo(" value of self.isok : %s , bgp is established." % self.isok)

        self.ospfc = ['no system router rtr3 ']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system router rtr3 create interface lan2 lan ']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system router rtr3 ip %s /24 nexthop %s vlan 0' % (self.sp1_lan2, self.vra8_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep((" VR2 config " + lab_credentials.get('ip_0014') + "/32, nexthop tga1."))
        # self.vr2cli = ["config t", "ip route %s 255.255.255.255 %s" % (self.static4, self.tga1_eth1), "ip route %s 255.255.255.255 %s" % (self.vr2static2, self.vra6_g5), "exit"]
        # for x in self.vr2cli:
        #    self.vrs[1]['vr_sess'].execute(x, timeout=180)

        self.step.genStep(" VR2 config static route %s, %s " % (self.vr2static, self.vr2static2))
        self.config_VR2_staticRoutes()

        self.step.genStep(" VR2 redistribute connected and static %s, %s." % (self.vr2static, self.vr2static2))
        self.VR2_redis_Connect_Static()

        self.step.genStep(" Check SP1 has %s route. " % self.tga1Eth1_with_zero)
        self.SP1_has_THE_route(self.tga1Eth1_with_zero)

        self.step.genStep(" Check SP1 has %s  and status is UP. " % self.tga1Eth1_with_zero)
        self.Remote_route_UP_in_SP1(self.tga1Eth1_with_zero)

        self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.tga1Eth1_with_zero)
        self.Remote_route_nextHop_status_in_SP1(self.tga1Eth1_with_zero, self.vra6_g2)

        self.step.genStep(" Check SP1 has %s VR2 route. " % self.vr2static_32)
        self.SP1_has_THE_route(self.vr2static_32)

        self.step.genStep(" Check SP1 has %s and status is DOWN. " % self.vr2static_32)
        self.Remote_route_DOWN_in_SP1(self.vr2static_32)

        self.step.genStep(" Check SP1 has %s VR2 route. " % self.vra6g5_with_zero)
        self.SP1_has_THE_route(self.vra6g5_with_zero)

        self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0019') + "/32 and status is UP. "))
        self.Remote_route_UP_in_SP1(self.vra6g5_with_zero)

        self.step.genStep(" Check SP1 has %s VR2 route. " % self.vr2static2_32)
        self.SP1_has_THE_route(self.vr2static2_32)

        self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0019') + "/32 and status is UP. "))
        self.Remote_route_UP_in_SP1(self.vr2static2_32)

        self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0019') + "/32 has correct next hop resolved. "))
        self.Remote_route_nextHop_status_in_SP1(self.vr2static2_32, self.vra6_g2)

        self.step.genStep(" Delete VR2 redistribute connected, only redistribute static. ")
        vrc4 = ['config t', 'router bgp 120', 'no redistribute connected', 'exit', 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        self.step.genStep(" Check SP1 has %s VR2 route. " % self.vr2static_32)
        self.SP1_has_NO_THE_route(self.vr2static_32)

        # Add VR7 tga1Eth1_with_zero in ospf
        self.vr2cli = ["config t", "router ospf 1", ("network %s 0.0.0.255 area 0.0.0.0") % self.tga1_eth1_zero, "exit",
                       "exit"]
        for x in self.vr2cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)

        self.step.genStep(" Check SP1 has %s route. " % self.vr2static_32)
        self.SP1_has_THE_route(self.vr2static_32)

        self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0014') + "/32 and status is UP. "))
        self.Remote_route_UP_in_SP1(self.vr2static)

        self.step.genStep((" Check SP1 " + lab_credentials.get('ip_0014') + "/32 has correct next hop resolved. "))
        self.Remote_route_nextHop_status_in_SP1(self.vr2static2, self.vra6_g2)

        self.step.genStep(" Check SP1 has %s route. " % self.vr2static2_32)
        self.SP1_has_THE_route(self.vr2static2_32)

        self.step.genStep(" Check SP1 has %s and status is UP. " % self.vr2static2_32)
        self.Remote_route_UP_in_SP1(self.vr2static2_32)

        self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vr2static2_32)
        self.Remote_route_nextHop_status_in_SP1(self.vr2static2_32, self.vra6_g2)

    def tearDown(self):
        # self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])

        self.ospfc = ['no bgp neighbor %s ' % self.vra2_g4, 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ospf interface lan2', 'ospf disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no subnet %s nexthop %s' % (self.tga1Eth1_with_zero, self.vra6_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no system router rtr3 ']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system router rtr3 create interface lan2 lan ']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = [('system router rtr3 ip %s /24 nexthop 0.0.0.0 vlan 0') % self.sp1_lan2]
        self.sp1.config_SP_OSPF(self.ospfc)

        vrc4 = ['config t', ('no ip route %s 255.255.255.255') % self.vr2static,
                ('no ip route %s 255.255.255.255') % self.vr2static2, 'no interface lo0']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router bgp 120', ('no ip route ' + lab_credentials.get('ip_0014') + ' 255.255.255.255'), 'no interface lo0']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1', 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no route-map 1117', 'no ip prefix-list 1117', 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
