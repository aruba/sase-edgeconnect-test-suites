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
    pytest.mark.ebgpMsamesub111,
    pytest.mark.mfirst,
    pytest.mark.systemtest_vxoa_bgp_multihop,
    pytest.mark.sameSub1,
    pytest.mark.sameS2
]
class Test_ipv4_Multihop_70_sameSubnet_ebgp(SystemVxoaBGPMultiHop, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            " SP1 lan2 has 3 VRs in same subnet, ospf running as igp. SP1 multihop ibgp (VR6)VR2, SP1 multihop ebgp (VR8)VR15.")
        self.step.genInfo(
            " SP1 ebgp with (VR7)VR16. VR2, VR15 redistribute routes to SP1, SP1 advertise them to VR7 and subnet share SP2.")
        self.step.genInfo(" This script only check the SP1 has proper routes and proper status. ")
        self.step.genInfo(
            " This script only check the SP1 has proper routes and proper status from alll these 3 ibgp peers. ")
        self.step.genInfo(
            " SP1 multihop ebgp (VR7)VR16 are interface. SP1 (VR6)VR2 are loopback ibgp. SP1 (VR8)VR15 are loopback ibgp.")

    def test_ipv4_Multihop_70_sameSubnet_ebgp(self):

        self.step.genInfo(" Cleanup bgp config, cleanup static route in SP1. ")
        self.cleanup_SP1_bgpConfig()
        self.cleanup_SP1_static_routes()

        self.Config_SP1_lo0()

        self.BGPMultiHop_VR6_VR2_VR8_VR15_VR7_VR16()
        self.No_Shut_VR6g2()

        self.step.genInfo("Shut SP1 lan1, lan0. ")
        self.ospfc = ['interface lan1 shutdown', 'interface lan0 shutdown']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Clean up VR6 static routes. ")
        self.VRs_delete_static(0, self.sp1lo0, "255.255.255.255")
        self.VRs_delete_static(0, self.lan2_zero, "255.255.255.0")
        self.VRs_delete_static(0, self.vra2g2_zero, "255.255.255.0")
        self.VRs_delete_static(0, self.tga1_eth1_zero, "255.255.255.0")
        self.VRs_delete_static(0, self.vr6static, "255.255.255.255")
        self.VRs_delete_static(0, self.vr6static2, "255.255.255.255")
        self.VRs_delete_static(0, self.vr6static3, "255.255.255.255")
        self.VRs_delete_static(0, self.vr6static4, "255.255.255.255")
        self.VRs_delete_static(0, self.vr6static5, "255.255.255.255")

        self.step.genStep(" Clean up VR2 static routes. ")
        self.VRs_delete_static(1, self.sp1lo0, "255.255.255.255")
        self.VRs_delete_static(1, self.lan2_zero, "255.255.255.0")
        self.VRs_delete_static(1, self.vr2static, "255.255.255.255")
        self.VRs_delete_static(1, self.vr2static2, "255.255.255.255")

        self.step.genStep(" Clean up VR8 static routes. ")
        self.VRs_delete_static(2, self.sp1lo0, "255.255.255.255")
        self.VRs_delete_static(2, self.lan2_zero, "255.255.255.0")
        self.VRs_delete_static(2, self.tga1_eth1_zero, "255.255.255.0")

        self.step.genStep(" Clean up VR15 static routes. ")
        self.VRs_delete_static(3, self.sp1lo0, "255.255.255.255")

        self.step.genStep(" Clean up VR7 static routes. ")
        self.VRs_delete_static(4, self.sp1lo0, "255.255.255.255")

        self.step.genStep(" Clean up VR16 static routes. ")
        self.VRs_delete_static(5, self.sp1lo0, "255.255.255.255")

        self.ospfc = ['no ip route %s /24  %s ' % (self.vra6g5_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no ip route %s /24  %s ' % (self.vra6g5_zero, self.vra4_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no ip route %s /24  %s ' % (self.vra6g4_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.Config_VRs_static_SP1lo0_sameSub()
        self.Config_VRs_static_lan2()

        self.step.genStep(" SP1 config mgmt route to VR2, VR15. ")
        self.SP1_config_mgmt_VR2_VR15()

        self.step.genStep(" VR16, VR7, SP1 have ospf. ")
        self.VR7_VR16_ospf_sameSub()

        self.step.genStep(" SP1 config ebgp VR16. ")
        self.VR7_VR16_ebgp_sameSub()
        self.isok10 = self.VR7_VR16_ebgp_sameSub_1()

        for y in range(3):
            if self.isok10 == 0:
                self.step.genInfo(" Delete SP1 ebgp config. ")
                self.ospfc = ["no bgp neighbor %s remote-as 3000 %s" % (self.vrc16_g4, self.peer_type_keyword), 'bgp disable']
                self.sp1.config_SP_OSPF(self.ospfc)

                self.step.genInfo(" Delete VR16 ebgp config.")
                self.vr2cli = ["config t", "no router bgp 3000", "exit"]
                for x in self.vr2cli:
                    self.vrs[5]['vr_sess'].execute(x, timeout=180)

                self.step.genInfo(" SP1 config ebgp . ")
                self.ospfc = [
                    "bgp disable",
                    "bgp neighbor %s remote-as 3000 %s" % (self.vrc16_g4, self.peer_type_keyword),
                    'bgp enable'
                ]
                self.sp1.config_SP_OSPF(self.ospfc)
                self.sp1.configRouteMapOnSP(self.vrc16_g4, 0)

                self.ospf6 = ["config t", "router bgp 3000", "router-id %s" % self.vr16ospfId,
                              "neighbor %s remote-as 120" % self.sp1_lan2,
                              "neighbor %s ebgp-multihop 10" % self.sp1_lan2, "exit", "exit"]
                for x in self.ospf6:
                    rt6 = self.out1 = self.vrs[5]['vr_sess'].execute(x)
                    self.step.genInfo(rt6)

                self.isok10 = self.chk_VR16_SPLan2_ebgp_samSub()
            else:
                self.step.genInfo(" VR16 SP1 Lan2 ebgp establish. ")
                break
        if self.isok10 == 0:
            raise AssertionError(" VR16 SP1 Lan2 ebgp not establish. ")

        self.step.genStep(" VR2 config lo0. ")
        self.VR2_config_lo0_sameSub()

        self.step.genStep(" VR2, VR6, SP1 have ospf. ")
        self.VR6_VR2_ospf_sameSub()

        self.step.genStep(" VR2 ibgp SP1 by loopback interface. ")
        self.isok100 = self.VR6_VR2_ibgp_sameSub()
        if self.isok100 == 0:
            self.step.genInfo(" value of self.isok100 : %s " % self.isok100)
            self.step.genStep(" Hitting the bug bgp not establish. ")
            for x in range(2):
                time.sleep(5)
                self.isok2 = self.reconfig_VR6_VR2_ibgp_sameSub()
                if self.isok2 == 1:
                    break
            if self.isok2 == 0:
                raise AssertionError(" BGP is still not established after delete config and reconfig 2 times. ")

        else:
            self.step.genInfo(" value of self.isok100 : %s , bgp is established." % self.isok100)

        self.step.genStep(" VR15 config lo0.")
        self.VR15_config_lo0_sameSub()

        self.step.genStep(" VR8, VR15, SP1 have ospf. ")
        self.VR8_VR15_ospf_sameSub()

        self.step.genStep(" VR8, SP1 ibgp by loopback. ")
        self.isok100 = self.VR8_VR15_ibgp_sameSub()
        if self.isok100 == 0:
            self.step.genInfo(" value of self.isok100 : %s " % self.isok100)
            self.step.genStep(" Hitting the bug bgp not establish. ")
            for x in range(2):
                time.sleep(5)
                self.isok2 = self.reconfig_VR8_VR15_ibgp_sameSub()
                if self.isok2 == 1:
                    break
            if self.isok2 == 0:
                raise AssertionError(" BGP is still not established after delete config and reconfig 2 times. ")

        else:
            self.step.genInfo(" value of self.isok100 : %s , bgp is established." % self.isok100)

        self.step.genStep(" VR16 config static routes. ")
        self.Config_VR16_static_sameSub()

        self.step.genStep(" VR16 redistribute static routes.")
        self.VR16_redis_static_sameSub()

        self.step.genStep(" SP1 has the route %s " % self.vr16static_32)
        self.SP1_has_THE_route(self.vr16static_32)

        self.step.genStep(" Check SP1 has %s and status is UP. " % self.vr16static_32)
        self.Remote_route_UP_in_SP1(self.vr16static_32)

        self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vr16static_32)
        self.Remote_route_nextHop_status_in_SP1(self.vr16static_32, self.vra7_g2)

        self.step.genStep(" VR2 has the route %s. Because it is ebgp. " % self.vr16static_32)
        self.VR2_has_the_route_sameSub(self.vr16static_32)

        self.step.genStep(" Check VR15 has %s. " % self.vr16static_32)
        self.VR15_has_the_route_sameSub(self.vr16static_32)

    def tearDown(self):
        self.cleanup_SP1_bgpConfig()
        self.ospfc = ['no interface lan1 shutdown', 'no interface lan0 shutdown']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no bgp neighbor %s ' % self.vr2lo0, 'no bgp neighbor %s ' % self.vr15lo0,
                      'no bgp neighbor %s ' % self.vrc16_g4, 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ospf interface lan2', 'ospf disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /32 %s ' % (self.vr15lo0, self.vra6_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /32 %s ' % (self.vr2lo0, self.vra6_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no subnet %s nexthop %s' % (self.tga1Eth1_with_zero, self.vra6_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no subnet %s/24 nexthop %s' % (self.tgb3_eth1_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no subnet %s nexthop %s' % (self.tgb3Eth1_with_zero, self.vra8_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.Delete_SP1_lo0()

        vrc4 = ['config t', 'no router ospf 1', 'no ip route %s 255.255.255.255' % self.sp1lo0, 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1', 'no router bgp 120', 'no ip route %s 255.255.255.255' % self.sp1lo0,
                'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1', 'no ip route %s 255.255.255.255' % self.sp1lo0, 'exit']
        for x in vrc4:
            self.vrs[2]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1', 'no router bgp 2000', 'no ip route %s 255.255.255.255' % self.sp1lo0,
                'exit']
        for x in vrc4:
            self.vrs[3]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1', 'no ip route %s 255.255.255.255' % self.sp1lo0, 'exit']
        for x in vrc4:
            self.vrs[4]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router bgp 120', 'no ip route %s 255.255.255.255' % self.vr2static,
                'no ip route %s 255.255.255.255' % self.vr2static2, 'no interface lo0', 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router bgp 3000', 'no ip route %s 255.255.255.255' % self.vr15static,
                'no ip route %s 255.255.255.255' % self.vr15static2, 'no interface lo0', 'exit']
        for x in vrc4:
            self.vrs[3]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no route-map 1112', 'no ip prefix-list 1112', 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        self.Delete_Vrs_static_lan2()
        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
