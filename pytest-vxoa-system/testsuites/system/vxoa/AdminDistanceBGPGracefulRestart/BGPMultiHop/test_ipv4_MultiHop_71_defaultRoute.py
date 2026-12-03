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
    pytest.mark.defRoutBGP,
    pytest.mark.systemtest_vxoa_bgp_multihop,
    pytest.mark.sameS2
]
class Test_ipv4_Multihop_71_defaultRoute(SystemVxoaBGPMultiHop, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo((" SP1 ebgp Vr16 skip VR7. SP1 ibgp VR6 skip VR2. In Vr4, config " + lab_credentials.get('ip_0018') + " Ping " + lab_credentials.get('ip_0018') + "  "))
        self.step.genInfo(
            (" VR16 redistribute 0.0.0.0 to SP1. SP1 change admin distance on ebgp 0.0.0.0 to 1, local 0.0.0.0 to 100."))
        self.step.genInfo((" VR6 redistribute connected, static " + lab_credentials.get('ip_0018') + " to SP1, SP1 has " + lab_credentials.get('ip_0018') + " down. "))
        self.step.genInfo(
            (" VR4 config " + lab_credentials.get('ip_0018') + " satic route nexthop SP1 lan1, ping 1.1.1.6. Because SP1 do not know " + lab_credentials.get('ip_0018') + ", forward to 0.0.0.0 which is the 0.0.0.0 from lan2 ebgp."))
        self.step.genInfo(
            (" SP1 should use ebgp 0.0.0.0 which is lan2 as the nexthop, use show subnet debug route lookup " + lab_credentials.get('ip_0018') + "/32."))
        self.step.genInfo((" " + lab_credentials.get('ip_0018') + "/32 is down in SP1."))

    def test_ipv4_Multihop_71_defaultRoute(self):

        self.step.genInfo(" Cleanup bgp config, cleanup static route in SP1. ")
        self.cleanup_SP1_bgpConfig()
        self.cleanup_SP1_static_routes()
        # self.BuildOverlay()
        self.Config_SP1_lo0()

        self.BGPMultiHop_VR6_VR2_VR7_VR16_VR4()
        self.No_Shut_VR6g2()

        self.step.genInfo("SP1 UP lan0, lan1, lan2.")
        self.SP1_defaultRoute_71()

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

        self.step.genStep(" Clean up VR7 static routes. ")
        self.VRs_delete_static(2, self.sp1lo0, ("255.255.255.255"))
        self.VRs_delete_static(2, self.vr7static, ("255.255.255.255"))
        self.VRs_delete_static(2, self.vr7static2, ("255.255.255.255"))
        self.VRs_delete_static(2, self.static1, ("255.255.255.255"))

        self.step.genStep(" Clean up VR16 static routes. ")
        self.VRs_delete_static(3, self.sp1lo0, ("255.255.255.255"))

        self.step.genStep(" Clean up VR4 static routes. ")
        self.VRs_delete_static(4, self.static1, ("255.255.255.255"))
        self.VRs_delete_static(4, self.vr6static, ("255.255.255.255"))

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
        self.config_SP1_mgmtRoute_to_VR6g5()

        self.step.genStep(" VR6 config static route to SP1 lan0. ")
        self.config_VR6_static_to_SP1_Lan0()

        self.step.genStep(" Config ibgp between SP1 Lan0 and VR6 G5. ")
        self.config_VR6_SP1Lan0_ibgp()

        self.step.genStep(" VR16, VR7, SP1 have ospf. ")
        self.VR7_VR16_ospf_defaultRoute()

        self.step.genStep(" SP1 config ebgp VR16. ")
        self.VR7_VR16_ebgp_defaultRoute()

        #######################################
        self.step.genStep((" Change ebgp to 1. Change wan0 0.0.0.0 AD local to bigger number. "))
        self.ospfc = ['system admin-distance remote-bgp 1', 'system admin-distance local 100']
        self.sp1.config_SP_OSPF(self.ospfc)

        #######################################
        self.step.genStep(
            " VR16 ebgp default-originate to SP1. Also VR6 config %s and redistribute it to SP1. " % self.vr6static)
        self.step.genInfo(" VR16 ebgp default-originate to SP1.")
        # self.ospf6 = ["config t", "router bgp 3000", "neighbor 10.21. default-originate", "exit", "exit"]
        self.ospf6 = ["config t", "router bgp 3000", "neighbor %s default-originate" % self.sp1_lan2, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genInfo(" VR6 config %s and redistribute it to SP1. " % self.vr6static)
        self.ospf6 = ["config t", ("ip route %s 255.255.255.255 %s") % (self.vr6static, self.tga3_eth1), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[0]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", "router bgp 120", "redistribute static", "redistribute connect", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[0]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

            #######################################
        self.step.genStep(" VR4 config %s static nexthop is SP1 lan1" % self.vr6static)
        self.ospf6 = ["config t", ("ip route %s 255.255.255.255 %s") % (self.vr6static, self.sp1_lan1), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[4]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genStep(" VR4 ping %s repeat 100 ." % self.vr6static)
        # self.step.genInfo(" ibgp redistribute static which nexthop SP1 can not reach.  ")
        self.ospf6 = ["ping %s repeat 100" % self.vr6static]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[4]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

            #######################################
        self.step.genStep(" Forward traffic for %s is going to ebgp path which is lan2. " % self.vr2static)
        self.out1 = self.sp1.Show_SubnetDebug_LookupRoute(self.vr6static)
        if self.out1['intf'] == 'lan2':
            self.step.genInfo(" Forwarding out correct - %s" % self.out1['intf'])
        else:
            self.step.genInfo(" Forwarding out wrong interface - %s" % self.out1['intf'])

            ########################################
        self.step.genStep(" SP1 has %s down. " % self.vr6static)
        # self.Remote_route_DOWN_in_SP1(self.vr6static_32)
        routeS = 0
        applianceCliToShell(self.spsessions[0])
        for num in range(1, 21):
            ret_ss = self.spsessions[0].execute("sc show subnet dump | grep %s" % self.vr6static_32)
            self.step.genInfo(ret_ss)
            self.lg = len(ret_ss)
            self.step.genInfo("long: %s" % len(ret_ss))
            if self.lg > 50:
                m1 = re.search(r'flags:DOWN', ret_ss)
                # self.step.genInfo(m1.group())
                if m1 != None:
                    routeS = 1
                    break
                else:
                    time.sleep(10)
            else:
                pass
        applianceShellToCli(self.spsessions[0])
        self.step.genInfo("routeS: %s" % routeS)
        if routeS == 0:
            raise AssertionError(" %s should be down, but it is not down" % self.vr6static_32)

    def tearDown(self):
        # self.delete_Overlay()
        self.cleanup_SP1_bgpConfig()
        self.ospfc = ['no bgp neighbor %s ' % self.vra6_g5, 'no bgp neighbor %s' % self.vrc16_g4,
                      'no ospf interface lan2', 'no bgp as-path-advertise enable', 'no bgp graceful-restart enable',
                      'no bgp asn 120', 'bgp disable', 'ospf disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /24 %s' % (self.vra6g5, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        # vrc4=['config t', 'no ip route %s 255.255.255.255 ' % self.vr6static, 'exit']
        # for x in vrc4:
        #    self.vrs[4]['vr_sess'].execute(x)               

        vrc4 = ['config t', 'no router bgp 120', ('no ip route %s 255.255.255.255') % self.vr6static, 'no interface lo0']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router bgp 3000', 'no router ospf 1', 'exit']
        for x in vrc4:
            self.vrs[3]['vr_sess'].execute(x)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
