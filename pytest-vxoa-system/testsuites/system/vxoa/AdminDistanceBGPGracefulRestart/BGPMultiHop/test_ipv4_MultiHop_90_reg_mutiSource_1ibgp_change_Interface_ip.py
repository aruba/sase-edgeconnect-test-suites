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
    pytest.mark.bgpmhreg1C3,
    pytest.mark.systemtest_vxoa_bgp_multihop,
    pytest.mark.regBMH1
]
class Test_ipv4_Multihop_90_reg_multSource_1ibgp_change_interface_ip(SystemVxoaBGPMultiHop, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(" SP1 lan0 skip VR2 and ibgp with VR6. ")
        self.step.genInfo((" Vr6 redistribute " + lab_credentials.get('ip_0013') + " and SP1 got it. SP1 lan0 change interface ip address."))
        self.step.genInfo((" SP1 lost bgp establishment, SP1 should not have " + lab_credentials.get('ip_0013') + " any more."))

    def test_ipv4_Multihop_90_reg_multiSource_1ibgp_change_interface_ip(self):
        self.step.genInfo(" Cleanup bgp config, cleanup static route in SP1. ")
        self.cleanup_SP1_bgpConfig()
        self.cleanup_SP1_static_routes()

        self.BGPMultiHop_VR6_VR2()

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

        (lab_credentials.get('ip_1553'))
        self.step.genStep("Setup SP1 lan0 interface ip address to be: %s" % self.sp1_lan0)
        self.ospfc = ['no system router rtr1']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system router rtr1 create interface lan0 lan',
                      ('system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0') % self.sp1_lan0,
                      'wr m']
        self.sp1.config_SP_OSPF(self.ospfc)
        time.sleep(10)
        self.step.genStep("Verify SP1 lan0 ip address is: %s" % self.sp1_lan0)
        sp1_lan0_ip = self.sp1.chk_interface_ip('lan0', str(self.sp1_lan0))
        if str(sp1_lan0_ip) != str(self.sp1_lan0):
            self.step.genInfo("SP1 lan0 ip address is: %s, not as expected: %s" % (sp1_lan0_ip, self.sp1_lan0))
        assert_true(str(sp1_lan0_ip) == str(self.sp1_lan0))

        ##########################################

        self.step.genStep(" Config management routes in SP1 in order to reach VR6 g5 interface. ")
        self.config_SP1_mgmtRoute_to_VR6g5()

        self.step.genStep(" Config SP1 has static route to reach the VR6 route next hop. ")
        self.sp1.configStaticRouteOnSP(self.tga3Eth1_with_32, self.vra2_g2, 'enable', 'enable', 'enable', 3, 0)

        self.step.genStep(" Config SP1 has static route to reach the VR6 route next hop. ")
        self.sp1.configStaticRouteOnSP(self.vra7g4_with_zero, self.vra2_g2, 'enable', 'enable', 'enable', 4, 0)

        ###########################################

        self.step.genStep(" VR6 config %s with metric 30. " % self.static1)
        self.vr2cli = ["config t", ("ip route %s 255.255.255.255 %s 30") % (self.static1, self.tga3_eth1), "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" VR6 config %s with metric 40. " % self.static1)
        self.vr2cli = ["config t", ("ip route %s 255.255.255.255 %s 40 ") % (self.static1, self.vra7_g4), "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        ###########################################
        self.step.genStep(" VR6 config ospf. ")
        self.vr2cli = ["config t", "router ospf 1", ("network %s 0.0.0.255 area 0.0.0.0") % self.vra6g5_zero,
                       ("network %s 0.0.0.255 area 0.0.0.0") % self.tga3_eth1_zero, "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" VR2 config ospf. ")
        self.vr2cli = ["config t", "router ospf 1", ("network %s 0.0.0.255 area 0.0.0.0") % self.vra6g5_zero,
                       ("network %s 0.0.0.255 area 0.0.0.0") % self.vra2g2_zero, "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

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

        self.step.genStep(" Config static route in VR6 and redistribute to bgp with route-map bmhreg. ")
        self.vr2cli = ["config t", "router bgp 120", "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

            #########################################

        self.step.genStep(" Check SP1 has %s route. " % self.static1_32)
        self.SP1_has_THE_route(self.static1_32)

        self.step.genStep(" Check SP1 %s has correct nexthop %s." % (self.static1_32, self.tga3_eth1))
        self.r1 = self.sp1.get_originalNH_subnetDump(self.static1_32)
        if self.r1 == self.tga3_eth1:
            self.step.genInfo(" SP1 has correct 1.1.1.1. ")
        else:
            raise AssertionError(" SP1 has wrong 1.1.1.1.")

        ##########################################

        self.step.genStep(" Change SP1 lan0 interface ip address to 10.21.65.123. ")
        self.ospfc = ['no system router rtr1']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['system router rtr1 create interface lan0 lan',
                      ('system router rtr1 ip ' + lab_credentials.get('ip_1391') + ' /24 nexthop ' + lab_credentials.get('ip_1392') + ' vlan 0')]
        self.sp1.config_SP_OSPF(self.ospfc)

        time.sleep(60)

        self.step.genStep(" SP1 does not have %s route. " % self.static1_32)
        self.SP1_has_NO_THE_route(self.static1_32)

        ###########################################

        self.flag1 = 0
        for x in range(5):
            self.step.genStep("x: %s" % x)
            self.step.genStep(" Change SP1 lan0 interface ip address to back to 10.21.65.10. ")
            self.ospfc = ['no system router rtr1']
            self.sp1.config_SP_OSPF(self.ospfc)

            self.ospfc = ['system router rtr1 create interface lan0 lan',
                          ('system router rtr1 ip ' + lab_credentials.get('ip_1389') + ' /24 nexthop ' + lab_credentials.get('ip_1392') + ' vlan 0')]
            self.sp1.config_SP_OSPF(self.ospfc)

            time.sleep(10)

            self.step.genStep(" Check rtr1 ip address is 10.21.65.10. ")
            self.r10 = self.sp1.chk_interface_ip('lan0', (lab_credentials.get('ip_1389')))
            if self.r10 == (lab_credentials.get('ip_1389')):
                self.step.genInfo(" SP1 lan0 has correct ip address now. ")
                self.flag1 = 1
                break
        self.step.genInfo("self.flag1: %s" % self.flag1)
        if self.flag1 == 0:
            raise AssertionError(" SP1 lan0 does not have correct ip address. ")

    def tearDown(self):

        self.step.genStep("Setup SP1 lan0 interface ip address to be: %s" % self.sp1_lan0)
        self.ospfc = ['no system router rtr1']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system router rtr1 create interface lan0 lan',
                      ('system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0') % self.sp1_lan0,
                      'wr m']
        self.sp1.config_SP_OSPF(self.ospfc)
        time.sleep(10)
        self.step.genStep("Verify SP1 lan0 ip address is: %s" % self.sp1_lan0)
        sp1_lan0_ip = self.sp1.chk_interface_ip('lan0', str(self.sp1_lan0))
        if str(sp1_lan0_ip) != str(self.sp1_lan0):
            self.step.genInfo("SP1 lan0 ip address is: %s, not as expected: %s" % (sp1_lan0_ip, self.sp1_lan0))
        assert_true(str(sp1_lan0_ip) == str(self.sp1_lan0))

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

        vrc4 = ['config t', 'no router ospf 1', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1', 'no router bgp 120', 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router bgp 120', ('no ip route %s 255.255.255.255') % self.vr2static,
                ('no ip route %s 255.255.255.255') % self.vr2static2, 'no interface lo0', 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no route-map bmhreg', 'no ip prefix-list bmhreg', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
