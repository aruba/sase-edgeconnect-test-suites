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
    pytest.mark.bgpSmallMetric2,
    pytest.mark.systemtest_vxoa_bgp_multihop,
    pytest.mark.regBMH1
]
class Test_ipv4_Multihop_80_reg_smallMetricStatic_delete(SystemVxoaBGPMultiHop, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(" SP1 lan0 skip VR2 and ibgp with VR6. ")
        self.step.genInfo((" Vr6 has " + lab_credentials.get('ip_0013') + " nexthop " + lab_credentials.get('ip_1398') + " which is self.tga3_eth1."))
        self.step.genInfo(
            " SP1 has two different static routes to reach self.tga3_eth1. SP1 picks the smaller metric one.")
        self.step.genInfo(" SP1 deletes the smallest meric static route, SP1 picks the one with bigger metric. ")

    def test_ipv4_Multihop_80_reg_smallMetricStatic_delete(self):
        self.step.genInfo(" Cleanup bgp config, cleanup static route in SP1. ")
        self.cleanup_SP1_bgpConfig()
        self.cleanup_SP1_static_routes()

        self.BGPMultiHop_VR6_VR2_VR4()

        self.No_Shut_VR6g2()
        # self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])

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

        ##########################################

        self.step.genStep(" Config management routes in SP1 in order to reach VR6 g5 interface. ")
        self.config_SP1_mgmtRoute_to_VR6g5()

        self.step.genStep(" Config SP1 has static route to reach the VR6 route next hop through lan0 metric 50. ")
        self.ospfc = ['subnet %s nexthop %s interface lan0 metric 50' % (self.tga3Eth1_with_32, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Config SP1 has static route to reach the VR6 route next hop through lan1 metric 30. ")
        self.ospfc = ['subnet %s nexthop %s interface lan1 metric 30' % (self.tga3Eth1_with_32, self.vra4_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        ###########################################

        self.step.genStep(" VR6 config %s " % self.static1)
        self.vr2cli = ["config t", ("ip route %s 255.255.255.255 %s ") % (self.static1, self.tga3_eth1), "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" VR6 config static to reach %s " % self.sp1_lan0)
        self.vr2cli = ["config t", ("ip route %s 255.255.255.0 %s ") % (self.lan0_zero, self.vra2_g4), "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

            ###########################################

        self.step.genStep(" VR6 config ospf. ")
        self.vr2cli = ["config t", "router ospf 1", "router-id %s" % self.vr6ospfId,
                       ("network %s 0.0.0.255 area 0.0.0.0") % self.vra6g5_zero,
                       ("network %s 0.0.0.255 area 0.0.0.0") % self.tga3_eth1_zero,
                       ("network %s 0.0.0.255 area 0.0.0.0") % self.vra6g6_zero, "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" Vr4 config ospf. ")
        self.vr2cli = ["config t", "router ospf 1", "router-id %s" % self.vr4ospfId,
                       ("network %s 0.0.0.255 area 0.0.0.0") % self.vra6g6_zero, "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[2]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" Verify VR6 and VR4 ospf establishment. ")
        z = 0
        while z <= 10:
            time.sleep(5)
            self.out1 = self.vrs[2]['vr_sess'].execute("sh ip ospf neighbor")
            self.vr2ospf = self.vr4.ShowIpOspfNeighbor(self.out1, self.vr6ospfId)
            self.step.genInfo(json.dumps(self.vr2ospf, indent=4))
            if self.vr2ospf['IP'] == self.vr6ospfId:
                if self.vr2ospf['State'] == 'FULL':
                    self.step.genInfo(" == VR4 and VR6 ospf is formed. == ")
                    z = 100
                else:
                    self.step.genInfo(" Vr4 and VR6 ospf is not formed, it is %s" % self.vr2ospf['State'])

        self.step.genStep(" VR2 config ospf. ")
        self.vr2cli = ["config t", "router ospf 1", "router-id %s" % self.vr2ospfId,
                       ("network %s 0.0.0.255 area 0.0.0.0") % self.vra6g5_zero, "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" Verify VR6 and VR2 ospf establishment. ")
        self.out1 = self.vrs[0]['vr_sess'].execute("sh ip ospf neighbor")
        self.vr2ospf = self.vr6.ShowIpOspfNeighbor(self.out1, self.vr2ospfId)
        self.step.genInfo(json.dumps(self.vr2ospf, indent=4))
        if self.vr2ospf['IP'] == self.vr2ospfId:
            if self.vr2ospf['State'] == 'FULL':
                self.step.genInfo(" == VR2 and VR6 ospf is formed. == ")
            else:
                self.step.genInfo(" Vr2 and VR6 ospf is not formed, it is %s" % self.vr2ospf['State'])
                raise AssertionError(" Vr2 and VR6 ospf is not formed. ")

                # self.step.genStep(" SP1 config ospf lan0. ")
        # self.ospfc=['ospf enable', 'bgp enable', 'bgp router-id %s' % self.sp1routerid, 'ospf interface lan0 area 0.0.0.0', 'no bgp as-path-advertise enable', 'no bgp graceful-restart enable']
        # self.sp1.config_SP_OSPF(self.ospfc)

        # self.isup=self.sp1.ChkOSPFNeighbor_State_Loop(self.vr2ospfId)
        # self.step.genInfo(json.dumps(self.isup, indent=4))
        # if self.isup == 'yes':
        #    self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr2ospfId)
        # else:
        #    self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr2ospfId)
        #    assert_equal(self.isup,'yes')        

        self.step.genStep(" Config ibgp between SP1 Lan0 and VR6 G5. ")
        self.rt1 = self.config_VR6_SP1Lan0_ibgp_reg()
        for x in range(3):
            if self.rt1 == 0:
                # self.out1 = self.spsessions[0].execute('no bgp neighbor %s ' % self.vra6_g5)
                self.out1 = self.spsessions[0].execute('bgp disable')
                time.sleep(5)
                self.out1 = self.spsessions[0].execute('bgp enable')
                # vrc4=['config t', 'no router bgp 120', 'exit']
                # for x in vrc4:
                #    self.vrs[0]['vr_sess'].execute(x)              
                self.rt1 = self.config_VR6_SP1Lan0_ibgp_reg()

        if self.rt1 == 0:
            raise AssertionError(" SP1 and VR6 ibgp not establish. ")

        self.step.genStep(" Config static route in VR6 and redistribute to bgp with route-map bmhreg. ")
        self.vr2cli = ["config t", "router bgp 120", "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

            #########################################

        self.step.genStep(" Check SP1 has %s route. " % self.static1_32)
        self.SP1_has_THE_route(self.static1_32)

        self.c1 = self.c2 = 0
        self.a = self.sp1.Show_SubnetDebug_LookupRoute(self.tga3_eth1)
        self.step.genInfo(json.dumps(self.a, indent=4))

        if self.a['intf'] == "lan1":
            self.c1 = 1
            self.step.genInfo(" forwarding out interface is correct . ")
        if self.beyond_9200:
            self.c2 = 1
        else:
            m1 = re.search(r'nexthop_%s_lan1' % self.vra4_g2, self.a['tunnel'])
            if m1 != None:
                self.step.genInfo(" forwarding out nexthop is correct . ")
                self.c2 = 1

        if self.c1 == 0 or self.c2 == 0:
            raise AssertionError(" Pick wrong static to forward out. ")

        #######################################
        self.step.genStep(" SP1 delete the static route with metric 30 - the smaller metric. ")
        self.ospfc = ['no subnet %s nexthop %s ' % (self.tga3Eth1_with_32, self.vra4_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.c1 = self.c2 = 0
        z = 0
        while z <= 10:
            time.sleep(5)
            self.a = self.sp1.Show_SubnetDebug_LookupRoute(self.tga3_eth1)
            self.step.genInfo(json.dumps(self.a, indent=4))

            if self.a['intf'] == "lan0":
                self.c1 = 1
                self.step.genInfo(" forwarding out interface is correct . ")
                if self.beyond_9200:
                    self.c2 = 1
                    z = 100
                else:
                    m1 = re.search(r'nexthop_%s_lan0' % self.vra2_g2, self.a['tunnel'])
                    if m1 != None:
                        self.step.genInfo(" forwarding out nexthop is correct . ")
                        self.c2 = 1
                        z = 100
            z = z + 1
        if self.c1 == 0 or self.c2 == 0:
            raise AssertionError(" Pick wrong static to forward out. ")

    def tearDown(self):
        # self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        self.out1 = self.spsessions[0].execute('no bgp neighbor %s ' % self.vrc16_g4)
        self.out1 = self.spsessions[0].execute('no bgp neighbor %s ' % self.vra6_g5)
        self.ospfc = ['no bgp neighbor %s ' % self.vr2lo0, 'no bgp neighbor %s ' % self.vr15lo0,
                      'no bgp neighbor %s ' % self.vrc16_g4, 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ospf interface lan2', 'no ospf interface lan0', 'ospf disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no subnet %s nexthop %s' % (self.tga3Eth1_with_32, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no subnet %s nexthop %s' % (self.wanem3Eth3_with_zero, self.vra7_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /24 %s' % (self.vra6g5_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /24 %s' % (self.vrc16g4_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.Delete_SP1_lo0()

        vrc4 = ['config t', ('no ip route %s 255.255.255.255') % self.static1, 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1', 'no router bgp 120', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1', 'no router bgp 120', 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1', 'exit']
        for x in vrc4:
            self.vrs[2]['vr_sess'].execute(x)

        vrc4 = ['config t', ('no ip route %s 255.255.255.0') % self.lan0_zero, 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no route-map bmhreg', 'no ip prefix-list bmhreg', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
