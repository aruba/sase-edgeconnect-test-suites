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
    pytest.mark.sames2ibgpReach,
    pytest.mark.mfirst,
    pytest.mark.systemtest_vxoa_bgp_multihop,
    pytest.mark.Test_ipv4_Multihop_70_sameSubnet_2_ibgp_Reach_otherBGP_SP2,
    pytest.mark.sameS2
]
class Test_ipv4_Multihop_70_sameSubnet_2_ibgp_Reach_otherBGP_SP2(SystemVxoaBGPMultiHop, TestCase):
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
        self.step.genInfo(
            " This script only check the SP1 has proper routes and proper status from all these 2 ibgp peers. ")
        self.step.genInfo(
            " SP1 multihop ebgp (VR7)VR16 are interface. SP1 (VR6)VR2 are loopback ibgp. SP1 (VR8)VR15 are loopback ibgp.")
        self.step.genInfo(
            (" VR15 redistribute " + lab_credentials.get('ip_0024') + ", VR2 redistribute " + lab_credentials.get('ip_0014') + ", VR15 and VR2 do not have route from each other, VR16 and SP1 have routes from both ibgp."))
        self.step.genInfo(
            (" VR15 redistribute " + lab_credentials.get('ip_0033') + " nexthop is tg, SP1 config static to tg, " + lab_credentials.get('ip_0033') + " is valid, VR16 and SP2 receive it from SP1. "))

    def test_ipv4_Multihop_70_sameSubnet_2_ibgp_Reach_otherBGP_SP2(self):
        self.build_just_tunnel()

        self.step.genInfo(" Cleanup bgp config, cleanup static route in SP1. ")
        self.cleanup_SP1_bgpConfig()
        self.cleanup_SP1_static_routes()

        self.Config_SP1_lo0()

        self.BGPMultiHop_VR6_VR2_VR8_VR15_VR7_VR16()
        self.No_Shut_VR6g2()

        self.step.genInfo("Shut SP1 lan1. ")
        self.ospfc = ['interface lan1 shutdown']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genInfo("Shut SP1 lan1, lan0. ")
        self.SP1_sameSub_70()

        self.step.genStep(" Clean up VR6 static routes. ")
        self.VRs_delete_static(0, self.sp1lo0, ("255.255.255.255"))
        self.VRs_delete_static(0, self.lan2_zero, ("255.255.255.0"))
        self.VRs_delete_static(0, self.vra2g2_zero, ("255.255.255.0"))
        self.VRs_delete_static(0, self.tga1_eth1_zero, ("255.255.255.0"))
        self.VRs_delete_static(0, self.vr6static, ("255.255.255.255"))
        self.VRs_delete_static(0, self.vr6static2, ("255.255.255.255"))
        self.VRs_delete_static(0, self.vr6static3, ("255.255.255.255"))
        self.VRs_delete_static(0, self.vr6static4, ("255.255.255.255"))
        self.VRs_delete_static(0, self.vr6static5, ("255.255.255.255"))

        self.step.genStep(" Clean up VR2 static routes. ")
        self.VRs_delete_static(1, self.sp1lo0, ("255.255.255.255"))
        self.VRs_delete_static(1, self.lan2_zero, ("255.255.255.0"))
        self.VRs_delete_static(1, self.vr2static, ("255.255.255.255"))
        self.VRs_delete_static(1, self.vr2static2, ("255.255.255.255"))

        self.step.genStep(" Clean up VR8 static routes. ")
        self.VRs_delete_static(2, self.sp1lo0, ("255.255.255.255"))
        self.VRs_delete_static(2, self.lan2_zero, ("255.255.255.0"))
        self.VRs_delete_static(2, self.tga1_eth1_zero, ("255.255.255.0"))

        self.step.genStep(" Clean up VR15 static routes. ")
        self.VRs_delete_static(3, self.sp1lo0, ("255.255.255.255"))

        self.step.genStep(" Clean up VR7 static routes. ")
        self.VRs_delete_static(4, self.sp1lo0, ("255.255.255.255"))

        self.step.genStep(" Clean up VR16 static routes. ")
        self.VRs_delete_static(5, self.sp1lo0, ("255.255.255.255"))

        self.Config_VRs_static_SP1lo0_sameSub()
        self.Config_VRs_static_lan2()

        self.step.genStep(" SP1 config mgmt route to VR2, VR15. ")
        self.SP1_config_mgmt_VR2_VR15()

        self.step.genStep(" VR16, VR7, SP1 have ospf. ")
        self.VR7_VR16_ospf_sameSub()

        self.step.genStep(" SP1 config ebgp VR16. ")
        self.VR7_VR16_ebgp_sameSub()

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

        self.step.genStep(" VR15 config static routes. ")
        self.VR15_config_static_sameSub()

        self.step.genStep(" VR15 redistribute static. ")
        self.VR15_redis_static_sameSub()

        self.step.genStep(" VR2 config static routes. ")
        self.Config_VR2_static_sameSub()

        self.step.genStep(" VR2 redistribute static routes.")
        self.VR2_redis_static_sameSub()

        self.step.genStep(" SP1 does NOT have the route %s " % self.vr15static_32)
        self.SP1_has_NO_THE_route(self.vr15static_32)

        self.step.genStep(" Check SP1 has %s route. " % self.vr15static2_32)
        self.SP1_has_THE_route(self.vr15static2_32)

        self.step.genStep(" Check SP1 has %s and status is UP. " % self.vr15static2_32)
        self.Remote_route_UP_in_SP1(self.vr15static2_32)

        self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vr15static2_32)
        self.Remote_route_nextHop_status_in_SP1(self.vr15static2_32, self.vra8_g2)

        self.step.genStep(" SP1 does NOT have the route %s " % self.vr2static_32)
        self.SP1_has_NO_THE_route(self.vr2static_32)

        self.step.genStep(" Check SP1 has %s route. " % self.vr2static2_32)
        self.SP1_has_THE_route(self.vr2static2_32)

        self.step.genStep(" Check SP1 has %s and status is UP. " % self.vr2static2_32)
        self.Remote_route_UP_in_SP1(self.vr2static2_32)

        self.step.genStep(" Check SP1 %s has correct next hop resolved. " % self.vr2static2_32)
        self.Remote_route_nextHop_status_in_SP1(self.vr2static2_32, self.vra6_g2)

        self.step.genStep(" Check VR2 does NOT have %s. Because it is another ibgp." % self.vr15static2_32)
        self.VR2_has_NO_the_route_sameSub(self.vr15static2_32)

        self.step.genStep(" Check VR2 does NOT have %s. Because it is another ibgp." % self.vr15static_32)
        self.VR2_has_NO_the_route_sameSub(self.vr15static_32)

        self.step.genStep(" Check VR15 does NOT have %s. Because it is another ibgp." % self.vr2static2_32)
        self.VR15_has_NO_the_route_sameSub(self.vr2static2_32)

        self.step.genStep(" Check VR15 does NOT have %s. Because it is another ibgp." % self.vr2static_32)
        self.VR15_has_NO_the_route_sameSub(self.vr2static_32)

        #############################################

        self.step.genStep(" VR16 has the route %s. Because it is ebgp. " % self.vr15static2_32)
        self.VR16_has_the_route_sameSub(self.vr15static2_32)

        self.step.genStep(" Check VR16 does not have %s. Because it is ebgp." % self.vr15static_32)
        self.VR16_has_NO_the_route_sameSub(self.vr15static_32)

        self.step.genStep(" VR16 has the route %s. Because it is ebgp. " % self.vr2static2_32)
        self.VR16_has_the_route_sameSub(self.vr2static2_32)

        self.step.genStep(" Check VR16 does not have %s. Because it is ebgp." % self.vr2static_32)
        self.VR16_has_NO_the_route_sameSub(self.vr2static_32)

        ###############################################
        # SP2 has these routes
        self.step.genStep(" SP2 does NOT have the route %s " % self.vr15static_32)
        self.SP2_has_NO_THE_route(self.vr15static_32)

        self.step.genStep(" Check SP2 has %s route. " % self.vr15static2_32)
        self.SP2_has_THE_route(self.vr15static2_32)

        self.step.genStep(" SP2 does NOT have the route %s " % self.vr2static_32)
        self.SP2_has_NO_THE_route(self.vr2static_32)

        self.step.genStep(" Check SP2 has %s route. " % self.vr2static2_32)
        self.SP2_has_THE_route(self.vr2static2_32)

    def tearDown(self):
        deleteTunnel(self.spsessions)
        self.cleanup_SP1_bgpConfig()
        # self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        self.out1 = self.spsessions[0].execute('no bgp neighbor %s ' % self.vrc16_g4)
        self.ospfc = ['no bgp neighbor %s ' % self.vr2lo0, 'no bgp neighbor %s ' % self.vr15lo0,
                      'no bgp neighbor %s ' % self.vrc16_g4, 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ospf interface lan2', 'ospf disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no subnet %s nexthop %s' % (self.tga1Eth1_with_zero, self.vra6_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no subnet %s nexthop %s' % (self.tgb3Eth1_with_zero, self.vra8_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.Delete_SP1_lo0()

        vrc4 = ['config t', 'no router ospf 1', 'exit']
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

        vrc4 = ['config t', 'no router ospf 1', 'exit']
        for x in vrc4:
            self.vrs[4]['vr_sess'].execute(x)

            # vrc4=['config t', 'no router ospf 1', 'no router bgp 120', 'exit']
        # for x in vrc4:
        #    self.vrs[5]['vr_sess'].execute(x)          

        vrc4 = ['config t', 'no router bgp 120', ('no ip route %s 255.255.255.255') % self.vr2static,
                ('no ip route %s 255.255.255.255') % self.vr2static2, 'no interface lo0', 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router bgp 3000', ('no ip route %s 255.255.255.255') % self.vr15static,
                ('no ip route %s 255.255.255.255') % self.vr15static2, 'no interface lo0', 'exit']
        for x in vrc4:
            self.vrs[3]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no route-map 1112', 'no ip prefix-list 1112', 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

            # vrc4=['config t', 'no router bgp 120', 'no ip route %s 255.255.255.255' % self.vr16static, 'no interface lo0', 'exit']
        # for x in vrc4:
        #    self.vrs[5]['vr_sess'].execute(x)         

        self.Delete_Vrs_static_lan2()
        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
