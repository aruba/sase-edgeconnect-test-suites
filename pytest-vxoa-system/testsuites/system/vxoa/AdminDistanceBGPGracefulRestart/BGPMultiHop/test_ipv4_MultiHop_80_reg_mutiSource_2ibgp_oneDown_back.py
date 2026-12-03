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
    pytest.mark.bgpmhregOneDBack,
    pytest.mark.systemtest_vxoa_bgp_multihop,
    pytest.mark.regBMH1
]
class Test_ipv4_Multihop_80_reg_multSource_2ibgp_oneDown_back(SystemVxoaBGPMultiHop, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            (" SP1 lan0 skip VR2 and ibgp with VR6. SP1 lan2 skip VR7, ibgp with VR16. VR6 and VR16 both redistribute " + lab_credentials.get('ip_0013') + " to SP1."))
        self.step.genInfo((" SP1 " + lab_credentials.get('ip_0013') + " from same protocol, the smaller metric win."))
        self.step.genInfo((" Config VR16 " + lab_credentials.get('ip_0013') + " metric smaller than VR6."))
        self.step.genInfo((" SP1 interface down lan2. SP1 install " + lab_credentials.get('ip_0013') + " from VR6 as the best route."))
        self.step.genInfo((" SP1 interface up lan2. SP1 install " + lab_credentials.get('ip_0013') + " from VR16 as the best route. "))

    def test_ipv4_Multihop_80_reg_multiSource_2ibgp_oneDown_back(self):
        self.step.genInfo(" Cleanup bgp config, cleanup static route in SP1. ")
        self.cleanup_SP1_bgpConfig()
        self.cleanup_SP1_static_routes()

        self.BGPMultiHop_VR6_VR2_VR7_VR16()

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

        self.step.genStep(" Clean up VR7 static routes. ")
        self.VRs_delete_static(2, self.sp1lo0, ("255.255.255.255"))
        self.VRs_delete_static(2, self.lan2_zero, ("255.255.255.0"))
        self.VRs_delete_static(2, self.tga1_eth1_zero, ("255.255.255.0"))

        self.step.genStep(" Clean up VR16 static routes. ")
        self.VRs_delete_static(3, self.sp1lo0, ("255.255.255.255"))

        ##########################################

        self.step.genStep(" Config management routes in SP1 in order to reach VR6 g5 interface. ")
        self.config_SP1_mgmtRoute_to_VR6g5()

        self.step.genStep(" Config management routes in SP1 in order to reach VR16 g4 interface. ")
        self.config_SP1_mgmtRoute_to_VR16g4()

        self.step.genStep(" Config SP1 has static route to reach the VR6 route next hop. ")
        self.sp1.configStaticRouteOnSP(self.tga3Eth1_with_32, self.vra2_g2, 'enable', 'enable', 'enable', 3, 0)

        self.step.genStep(" Config SP1 has static route to reach the VR16 route next hop. ")
        self.sp1.configStaticRouteOnSP(self.wanem3Eth3_with_zero, self.vra7_g2, 'enable', 'enable', 'enable', 4, 0)

        ###########################################
        self.step.genStep(" VR6 config %s . " % self.static1)
        self.vr2cli = ["config t", ("ip route %s 255.255.255.255 %s ") % (self.static1, self.tga3_eth1), "exit"]
        # self.vr2cli = ["config t", "ip route <redacted-ip> 255.255.255.255 <redacted-ip> 30" % (self.static1, self.tga3_eth1), "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

            ###########################################
        self.step.genStep(" VR6 config ospf. ")
        self.vr2cli = ["config t", "router ospf 1", "router-id %s" % self.vr6ospfId,
                       ("network %s 0.0.0.255 area 0.0.0.0") % self.vra6g5_zero,
                       ("network %s 0.0.0.255 area 0.0.0.0") % self.tga3_eth1_zero, "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" VR2 config ospf. ")
        self.vr2cli = ["config t", "router ospf 1", "router-id %s" % self.vr2ospfId,
                       ("network %s 0.0.0.255 area 0.0.0.0") % self.vra6g5_zero,
                       ("network %s 0.0.0.255 area 0.0.0.0") % self.vra2g2_zero, "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        z = 0
        while z <= 10:
            time.sleep(5)
            self.out1 = self.vrs[0]['vr_sess'].execute("sh ip ospf neighbor")
            self.vr2ospf = self.vr6.ShowIpOspfNeighbor(self.out1, self.vr2ospfId)
            self.step.genInfo(json.dumps(self.vr2ospf, indent=4))
            if self.vr2ospf['IP'] == self.vr2ospfId:
                if self.vr2ospf['State'] == 'FULL':
                    self.step.genInfo(" == VR2 and VR6 ospf is formed. == ")
                    z = 100
                else:
                    self.step.genInfo(" Vr2 and VR6 ospf is not formed, it is %s" % self.vr2ospf['State'])
            z = z + 1

        if z != 101:
            raise AssertionError(" Vr2 and VR6 ospf is not formed. ")

        self.step.genStep(" SP1 config ospf lan0. ")
        self.ospfc = ['ospf disable', 'bgp disable', 'bgp router-id %s' % self.sp1routerid,
                      ('ospf interface lan0 area 0.0.0.0'), 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'ospf enable', 'bgp enable']
        self.sp1.config_SP_OSPF(self.ospfc)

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

        self.step.genStep(" VR6 config prefix-list bmhreg.  ")
        self.vr2cli = ["config t", "ip prefix-list bmhreg permit %s" % self.static1_32, "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" VR6 config route-map bmhreg. ")
        self.vr2cli = ["config t", "route-map bmhreg permit", "match ip address prefix-list bmhreg", "set metric 30",
                       "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" Config static route in VR6 and redistribute to bgp with route-map bmhreg. ")
        self.vr2cli = ["config t", "router bgp 120", "neighbor %s route-map bmhreg out" % self.sp1_lan0,
                       "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

            #########################################
        #########################################
        self.step.genStep(" SP1 ospf with VR7. ")
        self.ospfc = ['ospf disable', 'bgp disable', 'bgp router-id %s' % self.sp1routerid,
                      ('ospf interface lan2 area 0.0.0.0'), 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'ospf enable', 'bgp enable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" VR7 config ospf.")
        self.vr2cli = ["config t", "router ospf 1", "router-id %s" % self.vr7ospfId,
                       ("network %s 0.0.0.255 area 0.0.0.0") % self.vra7g7_zero,
                       ("network %s 0.0.0.255 area 0.0.0.0") % self.lan2_zero, "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[2]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" VR16 config ospf.")
        self.vr2cli = ["config t", "router ospf 1", "router-id %s" % self.vr16ospfId,
                       ("network %s 0.0.0.255 area 0.0.0.0") % self.vra7g7_zero,
                       ("network %s 0.0.0.255 area 0.0.0.0") % self.wanem3eth3_zero, "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[3]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" Check SP1 ospf is formed with VR7. ")
        self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr7ospfId)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr7ospfId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr7ospfId)
            assert_equal(self.isup, 'yes')

        self.step.genStep(" Check VR7 ospf is formed with VR16. ")
        self.oflag = 0
        self.oflag = self.VR_ospf_check(2, self.vr16ospfId)
        if self.oflag == 1:
            self.step.genInfo(" VR7 and VR16 ospf is UP. ")
        else:
            self.step.genInfo(" VR7 and VR16 ospf is UP. ")
            raise AssertionError(" VR7 and VR16 ospf is UP. ")

        self.rt2 = self.Config_VR16_SP1_ibgp_reg()

        for x in range(3):
            if self.rt2 == 0:
                self.out1 = self.spsessions[0].execute('no bgp neighbor %s ' % self.vrc16_g4)
                vrc4 = ['config t', 'no router bgp 120', 'exit']
                for x in vrc4:
                    self.vrs[3]['vr_sess'].execute(x)
                time.sleep(3)
                self.rt2 = self.Config_VR16_SP1_ibgp_reg()

        if self.rt2 == 0:
            raise AssertionError(" SP1 and VR16 ibgp is not established. ")

        self.step.genStep(" VR16 config static route %s. " % self.static1)
        self.vr2cli = ["config t", ("ip route %s 255.255.255.255 %s 50") % (self.static1, self.wanem3_eth3), "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[3]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" VR16 config prefix-list bmhreg. ")
        self.vr2cli = ["config t", "ip prefix-list bmhreg permit %s" % self.static1_32, "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[3]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" VR16 config route-map. ")
        self.vr2cli = ["config t", "route-map bmhreg permit", "match ip address prefix-list bmhreg", "set metric 20",
                       "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[3]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" VR16 redistribute static. ")
        self.vr2cli = ["config t", "router bgp 120", "neighbor %s route-map bmhreg out" % self.sp1_lan2,
                       "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[3]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" Check SP1 has %s route. " % self.static1_32)
        self.SP1_has_THE_route(self.static1_32)

        self.step.genStep(" Check SP1 %s via correct source .")
        self.s1 = 0
        for x in range(10):
            if self.s1 != 1:
                time.sleep(5)
                self.r1 = self.sp1.get_route_local_EBGP_IBGP_source_subnetDump(self.static1_32)
                self.step.genInfo(self.r1)
                if self.r1 == self.vra6_g5:
                    self.step.genInfo(" %s is learned from %s - correct. " % (self.static1, self.vra6_g5))
                    self.s1 = 1
                else:
                    self.step.genInfo(" %s is not from correct source. " % self.static1)
                    self.s1 = 0
                    # raise AssertionError(" <redacted-ip> is not from correct source. ")

        if self.s1 == 0:
            self.step.genInfo((" " + lab_credentials.get('ip_0013') + " is not from correct source . "))
            raise AssertionError((" " + lab_credentials.get('ip_0013') + " is not from correct source . "))

        self.step.genStep(" Check SP1 %s metric should be 20. ")
        self.chk1 = 0
        for x in range(10):
            time.sleep(5)
            self.r1 = self.sp1.get_route_metric_subnetTable(self.static1_32)
            self.step.genInfo(self.r1)
            if self.r1 == '20':
                self.step.genInfo(" %s metric is 20 - correct. " % self.static1)
                self.chk1 = 1
                break
            else:
                self.step.genInfo(" %s metric is NOT 20. " % self.static1)

        if self.chk1 == 0:
            raise AssertionError((" " + lab_credentials.get('ip_0013') + " metric is NOT 20. "))

        self.step.genStep(" Check SP1 %s forward out correct interface .")
        self.r1 = self.sp1.Show_SubnetDebug_LookupRoute(self.static1)
        self.step.genInfo(self.r1)
        if self.r1["intf"] == 'lan2':
            self.step.genInfo(" %s is forwarding correct interface %s. " % (self.static1, self.r1))
        else:
            self.step.genInfo(" %s is forwarding interface %s - not correct. " % (self.static1, self.r1))
            raise AssertionError((" " + lab_credentials.get('ip_0013') + " is forwarding interface not lan2. "))

        #####################################

        self.step.genStep(" SP1 shut interface lan2. ")
        self.ospfc = ['interface lan2 shut']
        self.sp1.config_SP_OSPF(self.ospfc)

        time.sleep(60)

        self.step.genStep(" Check SP1 has %s route. " % self.static1_32)
        self.SP1_has_THE_route(self.static1_32)

        self.step.genStep(" Check SP1 %s via correct source .")
        self.s1 = 0
        for x in range(10):
            if self.s1 != 1:
                time.sleep(5)
                self.r1 = self.sp1.get_route_local_EBGP_IBGP_source_subnetDump(self.static1_32)
                self.step.genInfo(self.r1)
                if self.r1 == self.vra6_g5:
                    self.step.genInfo(" %s is learned from %s - correct. " % (self.static1, self.vra6_g5))
                    self.s1 = 1
                else:
                    self.step.genInfo(" %s is not from correct source. " % self.static1)
                    self.s1 = 0
                    # raise AssertionError(" <redacted-ip> is not from correct source. ")

        if self.s1 == 0:
            self.step.genInfo((" " + lab_credentials.get('ip_0013') + " is not from correct source . "))
            raise AssertionError((" " + lab_credentials.get('ip_0013') + " is not from correct source . "))

        self.step.genStep(" Check SP1 %s metric should be 30. ")
        self.r1 = self.sp1.get_route_metric_subnetTable(self.static1_32)
        self.step.genInfo(self.r1)
        if self.r1 == '30':
            self.step.genInfo(" %s metric is 30 - correct. " % self.static1)
        else:
            self.step.genInfo(" %s metric is NOT 30. " % self.static1)
            raise AssertionError(" %s metric is NOT 30. " % self.static1)

        self.step.genStep(" Check SP1 %s forward out correct interface .")
        self.r1 = self.sp1.Show_SubnetDebug_LookupRoute(self.static1)
        self.step.genInfo(self.r1)
        if self.r1["intf"] == 'lan0':
            self.step.genInfo(" %s is forwarding correct interface %s. " % (self.static1, self.r1))
        else:
            self.step.genInfo(" %s is forwarding interface %s - not correct. " % (self.static1, self.r1))
            raise AssertionError((" " + lab_credentials.get('ip_0013') + " is forwarding interface not lan2. "))

        #############################################

        self.step.genStep(" SP1 NO shut interface lan2. ")
        self.ospfc = ['no interface lan2 shut']
        self.sp1.config_SP_OSPF(self.ospfc)

        time.sleep(30)

        self.vr2cli = ["config t", "no router bgp 120", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[3]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.ospfc = ['no bgp neighbor %s ' % self.vrc16_g4]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.rt2 = self.Config_VR16_SP1_ibgp_reg()

        for x in range(3):
            if self.rt2 == 0:
                self.out1 = self.spsessions[0].execute('no bgp neighbor %s ' % self.vrc16_g4)
                vrc4 = ['config t', 'no router bgp 120', 'exit']
                for x in vrc4:
                    self.vrs[3]['vr_sess'].execute(x)
                time.sleep(3)
                self.rt2 = self.Config_VR16_SP1_ibgp_reg()

        if self.rt2 == 0:
            raise AssertionError(" SP1 and VR16 ibgp is not established. ")

        self.step.genStep(" VR16 redistribute static. ")
        self.vr2cli = ["config t", "router bgp 120", "neighbor %s route-map bmhreg out" % self.sp1_lan2,
                       "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[3]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" Check SP1 has %s route. " % self.static1_32)
        self.SP1_has_THE_route(self.static1_32)

        self.step.genStep(" Check SP1 %s via correct source .")
        self.s1 = 0
        for x in range(10):
            if self.s1 != 1:
                time.sleep(5)
                self.r1 = self.sp1.get_route_local_EBGP_IBGP_source_subnetDump(self.static1_32)
                self.step.genInfo(self.r1)
                if self.r1 == self.vrc16_g4:
                    self.step.genInfo(" %s is learned from %s - correct. " % (self.static1, self.vrc16_g4))
                    self.s1 = 1
                else:
                    self.step.genInfo(" %s is not from correct source. " % self.static1)
                    self.s1 = 0
                    # raise AssertionError(" <redacted-ip> is not from correct source. ")

        if self.s1 == 0:
            self.step.genInfo((" " + lab_credentials.get('ip_0013') + " is not from correct source . "))
            raise AssertionError((" " + lab_credentials.get('ip_0013') + " is not from correct source . "))

        self.step.genStep(" Check SP1 %s metric should be 20. ")
        self.r1 = self.sp1.get_route_metric_subnetTable(self.static1_32)
        self.step.genInfo(self.r1)
        if self.r1 == '20':
            self.step.genInfo(" %s metric is 20 - correct. " % self.static1)
        else:
            self.step.genInfo(" %s metric is NOT 20. " % self.static1)
            raise AssertionError(" %s metric is NOT 20. " % self.static1)

        self.step.genStep(" Check SP1 %s forward out correct interface .")
        self.r1 = self.sp1.Show_SubnetDebug_LookupRoute(self.static1)
        self.step.genInfo(self.r1)
        if self.r1["intf"] == 'lan2':
            self.step.genInfo(" %s is forwarding correct interface %s. " % (self.static1, self.r1))
        else:
            self.step.genInfo(" %s is forwarding interface %s - not correct. " % (self.static1, self.r1))
            raise AssertionError((" " + lab_credentials.get('ip_0013') + " is forwarding interface not lan2. "))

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

        vrc4 = ['config t', ('no ip route %s 255.255.255.255') % self.static1, 'exit']
        for x in vrc4:
            self.vrs[3]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1', 'no router bgp 120', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1', 'no router bgp 120', 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1', 'exit']
        for x in vrc4:
            self.vrs[2]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1', 'no router bgp 2000', 'exit']
        for x in vrc4:
            self.vrs[3]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router bgp 120', ('no ip route %s 255.255.255.255') % self.static1,
                ('no ip route %s 255.255.255.255') % self.vr2static2, 'no interface lo0', 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router bgp 3000', ('no ip route %s 255.255.255.255') % self.static1,
                ('no ip route %s 255.255.255.255') % self.vr15static2, 'no interface lo0', 'exit']
        for x in vrc4:
            self.vrs[3]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no route-map 1112', 'no ip prefix-list 1112', 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no route-map bmhreg', 'no ip prefix-list bmhreg', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no route-map bmhreg', 'no ip prefix-list bmhreg', 'exit']
        for x in vrc4:
            self.vrs[3]['vr_sess'].execute(x)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
