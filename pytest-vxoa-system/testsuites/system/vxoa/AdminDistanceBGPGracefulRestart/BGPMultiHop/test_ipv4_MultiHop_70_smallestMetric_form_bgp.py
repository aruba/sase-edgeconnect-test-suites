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
    pytest.mark.allUp22,
    pytest.mark.mfirst,
    pytest.mark.systemtest_vxoa_bgp_multihop,
    pytest.mark.connS1,
    pytest.mark.sameS2
]
class Test_ipv4_Multihop_70_smallestMetric_form_bgp(SystemVxoaBGPMultiHop, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(" SP1 ibgp with VR6 through 2 paths, one skip VR2, the other skip VR4. ")
        self.step.genInfo(
            " SP1 config 2 mgmt routes to reach VR6 G5, one mgmt route with metric 20, the other mgmt route with metric 10. ")
        self.step.genInfo(" SP uses the smallest metric to reach the destination to form the bgp.")
        self.step.genInfo(" ")

    def test_ipv4_Multihop_70_smallestMetric_form_bgp(self):

        self.step.genInfo(" Cleanup bgp config, cleanup static route in SP1. ")
        self.cleanup_SP1_bgpConfig()
        self.cleanup_SP1_static_routes()

        self.BGPMultiHop_VR6_VR2_VR4_smallMetric()
        self.Shut_VR6g2()

        self.step.genStep(" SP1 no shut lan0 lan1, shut lan2. ")
        self.ospfc = ['no interface lan1 shutdown', 'no interface lan0 shutdown', 'interface lan2 shutdown']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no bgp neighbor %s ' % self.vra6_g5]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Delete static route in VR6. ")
        self.VRs_delete_static(0, (lab_credentials.get('ip_0014')), ("255.255.255.255"))

        self.step.genStep(" Delete static route in VR2. ")
        self.VRs_delete_static(0, (lab_credentials.get('ip_0013')), ("255.255.255.255"))

        self.step.genStep(" Delete management routes in SP1 in order to reach VR6 g5 interface. ")
        self.ospfc = ['no ip route %s /24  %s ' % (self.vra6g5_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no ip route %s /24  %s ' % (self.vra6g5_zero, self.vra4_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Config management routes in SP1 in order to reach VR6 g5 interface. ")
        # self.config_SP1_mgmtRoute_to_VR6g5()
        self.ospfc = ['ip route %s /24 %s lan0 10 ' % (self.vra6g5_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['ip route %s /24 %s lan1 20' % (self.vra6g5_zero, self.vra4_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        time.sleep(30)
        self.step.genStep(" Check which path will go to %s " % self.vra6g5_zero)
        self.take_smallestMetric(self.vra6_g5, 'lan0', 0)

        self.VR6_config_2_static_to_SP1()

        self.step.genStep(" VR6 config ospf with VR2. VR6 config ospf with VR4. ")
        self.vr2cli = ["config t", "router ospf 1", "router-id %s" % self.vr6ospfId,
                       ("network %s 0.0.0.255 area 0.0.0.0") % self.vra6g5_zero,
                       ("network %s 0.0.0.255 area 0.0.0.0") % self.vra6g6_zero, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.step.genStep(" VR2 config ospf with VR6.")
        self.vr2cli = ["config t", "router ospf 1", "router0d %s" % self.vr2ospfId,
                       ("network %s 0.0.0.255 area 0.0.0.0") % self.vra2g4_zero, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)

        self.step.genStep(" VR4 config ospf with VR6.")
        self.vr2cli = ["config t", "router ospf 1", "router-id %s" % self.vr4ospfId,
                       ("network %s 0.0.0.255 area 0.0.0.0") % self.vra4g5_zero, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.step.genInfo(" Check VR2 ospf establish with VR6. ")
        z = 0
        while z <= 10:
            time.sleep(5)
            self.out1 = self.vrs[1]['vr_sess'].execute("sh ip ospf neighbor")
            self.vr2ospf = self.vr2.ShowIpOspfNeighbor(self.out1, self.vr6ospfId)
            self.step.genInfo(json.dumps(self.vr2ospf, indent=4))
            if self.vr2ospf['IP'] == self.vr6ospfId:
                if self.vr2ospf['State'] == 'FULL':
                    self.step.genInfo(" == VR2 and VR6 ospf is formed. == ")
                    z = 100
                else:
                    self.step.genInfo(" Vr2 and VR6 ospf is not formed, it is %s" % self.vr2ospf['State'])
            z = z + 1

        if z != 101:
            raise AssertionError(" Vr2 and VR6 ospf is not formed. ")

        self.step.genInfo(" Check VR4 ospf establish with VR6. ")
        self.out3 = self.vrs[2]['vr_sess'].execute("sh ip ospf neighbor")
        self.vr3ospf = self.vr2.ShowIpOspfNeighbor(self.out3, self.vr6ospfId)
        self.step.genInfo(json.dumps(self.vr3ospf, indent=4))

        self.step.genStep(" Config ibgp between SP1 Lan0 and VR6 G5. ")
        self.config_VR6_SP1Lan0_ibgp()

        self.step.genStep(" VR6 redistribute connect to ibgp. ")
        self.VR6_redis_Connect_Static_to_SP1()

        self.step.genStep(" Check SP1 has %s VR2 route. " % self.vr6static_32)
        self.SP1_has_THE_route(self.vr6static_32)

        self.step.genStep(" Check SP1 has %s and status is DOWN. " % self.vr6static_32)
        self.Remote_route_DOWN_in_SP1(self.vr6static_32)

        #################################################
        # change matric number

        self.step.genStep(" Config management routes in SP1 in order to reach VR6 g5 interface. ")
        # self.config_SP1_mgmtRoute_to_VR6g5()
        self.ospfc = ['ip route %s /24 %s lan0 30' % (self.vra6g5_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['ip route %s /24 %s lan1 10' % (self.vra6g5_zero, self.vra4_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Check which path will go to %s " % self.vra6g5_zero)
        self.take_smallestMetric(self.vra6_g5, 'lan1', 0)

        self.ospfc = ['no bgp neighbor %s ' % self.vra6_g5, 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['bgp enable', 'bgp neighbor %s remote-as 120 %s' % (self.vra6_g5, self.peer_type_keyword)]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vra6_g5)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vra6_g5, 0)

        time.sleep(20)
        self.step.genStep("Verify SP1 Lan1, VRA6 iBGP is established ")
        for x in range(5):
            time.sleep(10)
            bgpup = self.sp1.verifyBGPPeerState(self.vra6_g5)
            if bgpup == 1:
                self.step.genInfo(' == SP1 Lan1 ibgp with VRA6 is UP.')
                break
            else:
                self.step.genInfo('== SP1 Lan1 ibgp with VRA6 is NOT up. ==')
                assert_equal(bgpup, '1')

    def AAtearDown(self):
        self.No_Shut_VR6g2()
        self.cleanup_SP1_bgpConfig()
        self.out1 = self.spsessions[0].execute('no bgp neighbor %s ' % self.vrc16_g4)
        # self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        self.ospfc = ['no bgp neighbor %s ' % self.vra6_g5, 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /24 %s' % (self.vra6g5_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /24 %s' % (self.vra6g5_zero, self.vra4_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Delete management routes in SP1 in order to reach VR6 g5 interface. ")
        self.ospfc = ['no ip route %s /24  %s ' % (self.vra6g5_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no ip route %s /24  %s ' % (self.vra6g5_zero, self.vra4_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no subnet %s nexthop %s' % (self.tga3Eth1_with_32, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.cleanup_SP1_static_routes()

        self.step.genStep(" VR6 delete static routes to %s " % self.vra2g2_zero)
        self.vr2cli = ["config t", ("no ip route %s 255.255.255.0") % self.vra2g2_zero, "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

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
