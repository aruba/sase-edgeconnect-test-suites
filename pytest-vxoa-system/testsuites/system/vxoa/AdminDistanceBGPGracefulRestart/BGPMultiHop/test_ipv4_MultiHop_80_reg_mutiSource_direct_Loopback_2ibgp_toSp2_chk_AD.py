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
    pytest.mark.bgpmhreg520C,
    pytest.mark.systemtest_vxoa_bgp_multihop,
    pytest.mark.regDirect1,
    pytest.mark.regBMH1
]
class Test_ipv4_Multihop_80_reg_multSource_direct_Loopback_2ibgp_toSP2_chk_AD(SystemVxoaBGPMultiHop, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            " This is regression test case (no bgp multihop). SP1 loopback direct ibgp with VR2 loopback, SP1 loopback direct ibgp with VR7 loopback.")
        self.step.genInfo(
            (" VR2 redistribute " + lab_credentials.get('ip_0013') + "/32 with metric 30 to SP1. VR7 redistribute " + lab_credentials.get('ip_0013') + "/32 with metric 20 to SP1. "))
        self.step.genInfo((" SP1 store " + lab_credentials.get('ip_0013') + "/32 source from VR7 because it has smaller metric number."))
        self.step.genInfo((" SP1 subnet share " + lab_credentials.get('ip_0013') + "/32 to SP2. Sp2 has " + lab_credentials.get('ip_0013') + "/32 AD is 20."))

    def test_ipv4_Multihop_80_reg_multiSource_direct_Loopback_2ibgp_toSP2_chk_AD(self):

        self.step.genInfo(" Cleanup bgp config, cleanup static route in SP1. ")
        self.cleanup_SP1_bgpConfig()
        self.cleanup_SP1_static_routes()

        self.step.genStep("Build overlay between SP1 and SP2.")
        self.BuildOverlay()

        self.BGPMultiHop_VR2_VR7()

        self.No_Shut_VR6g2()
        # self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])

        self.step.genStep(" Clean up VR2 static routes. ")
        self.VRs_delete_static(0, self.sp1lo0, ("255.255.255.255"))
        self.VRs_delete_static(0, self.lan2_zero, ("255.255.255.0"))
        self.VRs_delete_static(0, self.vra2g2_zero, ("255.255.255.0"))
        self.VRs_delete_static(0, self.tga1_eth1_zero, ("255.255.255.0"))
        self.VRs_delete_static(0, self.vr6static, ("255.255.255.255"))
        self.VRs_delete_static(0, self.vr6static2, ("255.255.255.255"))
        self.VRs_delete_static(0, self.vr6static3, ("255.255.255.255"))
        self.VRs_delete_static(0, self.vr6static4, ("255.255.255.255"))
        self.VRs_delete_static(0, self.static1, ("255.255.255.255"))

        self.step.genStep(" Clean up VR7 static routes. ")
        self.VRs_delete_static(1, self.sp1lo0, ("255.255.255.255"))
        self.VRs_delete_static(1, self.lan2_zero, ("255.255.255.0"))
        self.VRs_delete_static(1, self.vr2static, ("255.255.255.255"))
        self.VRs_delete_static(1, self.vr2static2, ("255.255.255.255"))
        self.VRs_delete_static(1, self.vr7lo0, ("255.255.255.255"))

        #########################################

        self.step.genStep(" SP1 config subnet share bgp routes. ")
        if not self.beyond_821x:
            self.ospfc = ['system auto-subnet bgp-redistribute enable']
        else:
            self.ospfc = ['rtmap custom_rtmap_to_subsh 20 set setstr action:permit']
        self.sp1.config_SP_OSPF(self.ospfc)

        #########################################
        self.step.genStep(" VR2 config loopback.")
        self.vr2cli = ["config t", "interface loopback 0", ("ip address %s 255.255.255.255") % self.vr2lo0, "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" VR7 config loopback. ")
        self.vr2cli = ["config t", "interface loopback 0", ("ip address %s 255.255.255.255") % self.vr7lo0, "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" SP1 config loopback lo0. ")
        self.ospfc = [('interface lo0 virtual loopback ipaddress %s netmask 255.255.255.255') % self.sp1lo0]
        self.sp1.config_SP_OSPF(self.ospfc)

        #####################################################
        self.step.genStep(" Config management routes in SP1 in order to reach VR2 loopback interface. ")
        self.ospfc = ['ip route %s /32 %s lan0' % (self.vr2lo0, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Config management routes in SP1 in order to reach VR7 loopback interface. ")
        self.ospfc = ['ip route %s /32 %s lan2' % (self.vr7lo0, self.vra7_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep((" Config SP1 has static route to reach the VR2 " + lab_credentials.get('ip_0013') + "/32 route next hop. "))
        self.sp1.configStaticRouteOnSP(self.tga1Eth1_with_zero, self.vra2_g2, 'enable', 'enable', 'enable', 3, 0)

        self.step.genStep((" Config SP1 has static route to reach the VR7 " + lab_credentials.get('ip_0013') + "/32 route next hop. "))
        self.sp1.configStaticRouteOnSP(self.tga4Eth1_with_zero, self.vra7_g2, 'enable', 'enable', 'enable', 4, 0)

        ##########################################

        self.step.genStep(" VR2 config static route to reach SP loopback. ")
        self.vr2cli = ["config t", ("ip route %s 255.255.255.255 %s") % (self.sp1lo0, self.sp1_lan0), "exit"]

        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" VR7 config static route to reach SP loopback. ")
        self.vr2cli = ["config t", ("ip route %s 255.255.255.255 %s") % (self.sp1lo0, self.sp1_lan2), "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

            #################################################

        self.step.genStep((" VR2 config " + lab_credentials.get('ip_0013') + "/32 nexthop 10.21.64.20."))
        self.vr2cli = ["config t", ("ip route %s 255.255.255.255 %s") % (self.static1, self.tga1_eth1), "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep((" VR2 config route-mp bmhreg to have " + lab_credentials.get('ip_0013') + "/32 metric 20 redistribute to SP1."))
        self.vr2cli = ["config t", "ip prefix-list bmhreg permit %s" % self.static1_32, "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.vr2cli = ["config t", "route-map bmhreg permit 10", "match ip address prefix-list bmhreg", "set metric 30",
                       "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

            # self.step.genStep("VR2 config route-map bmhreg on bgp neighbor .")
        # self.vr2cli = ["config t", "router bgp 120", "neigh %s route-map bmhreg out" % self.sp1lo0, "exit", "exit"]
        # for x in self.vr2cli:
        #    self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)    
        #    self.step.genInfo(self.out1)  

        ##########################################

        self.step.genStep((" VR7 config " + lab_credentials.get('ip_0013') + "/32 nexthop 10.21.83.20."))
        self.vr2cli = ["config t", ("ip route %s 255.255.255.255 %s") % (self.static1, self.tga4_eth1), "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep((" VR7 config route-mp bmhreg to have " + lab_credentials.get('ip_0013') + "/32 metric 20 redistribute to SP1."))
        self.vr2cli = ["config t", "ip prefix-list bmhreg permit %s" % self.static1_32, "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.vr2cli = ["config t", "route-map bmhreg permit 10", "match ip address prefix-list bmhreg", "set metric 20",
                       "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

            # self.step.genStep("VR7 config route-map bmhreg on bgp neighbor .")
        # self.vr2cli = ["config t", "router bgp 120", "neigh %s route-map bmhreg out" % self.sp1lo0, "exit", "exit"]
        # for x in self.vr2cli:
        #    self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)    
        #    self.step.genInfo(self.out1)          

        ##########################################

        self.step.genStep(" SP1 config ibgp direct with VR2. NO bgp multihop.")
        self.ospfc = ["bgp router-id %s" % self.sp1routerid, "bgp asn 120",
                      "bgp neighbor %s remote-as 120 %s" % (self.vr2lo0, self.peer_type_keyword), "bgp enable"]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vr2lo0, 0)

        self.step.genStep(" VR2 config ibgp with SP1")
        self.vr2cli = ["config t", "router bgp 120", "neighbor %s remote-as 120" % self.sp1lo0,
                       "neighbor %s update-source loopback 0" % self.sp1lo0,
                       "neighbor %s soft-reconfiguration inbound" % self.sp1lo0, "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep("VR2 config route-map bmhreg on bgp neighbor .")
        self.vr2cli = ["config t", "router bgp 120", "neigh %s route-map bmhreg out" % self.sp1lo0, "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        bgpup1 = self.sp1.verifyBGPPeerState(self.vr2lo0)
        self.step.genInfo("The value: %s" % bgpup1)
        if bgpup1 == 1:
            self.step.genInfo(' == SP1 Lan0 Ibgp with VR2 is UP.')
        else:
            self.step.genInfo('== SP1 Lan0 Ibgp with VR2 is NOT up. ==')
            assert_equal(bgpup1, '1')

            ###########################################

        self.step.genStep(" VR2 config %s." % self.static1)
        self.vr2cli = ["config t", ("ip route %s 255.255.255.255 %s 30") % (self.static1, self.tga1_eth1), "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" VR2 config prefix-list bmhreg.  ")
        self.vr2cli = ["config t", "ip prefix-list bmhreg permit %s" % self.static1_32, "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" VR2 config route-map bmhreg. ")
        self.vr2cli = ["config t", "route-map bmhreg permit", "match ip address prefix-list bmhreg", "set metric 30",
                       "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" Config static route in VR2 and redistribute to bgp with route-map bmhreg. ")
        self.vr2cli = ["config t", "router bgp 120", "neighbor %s route-map bmhreg out" % self.sp1_lan0,
                       "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

            ###########################################

        self.step.genStep(" SP1 config ibgp direct with VR7. NO bgp multihop.")
        self.ospfc = ["bgp neighbor %s remote-as 120 %s" % (self.vr7lo0, self.peer_type_keyword)]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vr7lo0, 0)

        self.step.genStep(" VR7 config ibgp with SP1")
        self.vr2cli = ["config t", "router bgp 120", "neighbor %s remote-as 120" % self.sp1lo0,
                       "neighbor %s update-source loopback 0" % self.sp1lo0,
                       "neighbor %s soft-reconfiguration inbound" % self.sp1lo0, "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep("VR7 config route-map bmhreg on bgp neighbor .")
        self.vr2cli = ["config t", "router bgp 120", "neigh %s route-map bmhreg out" % self.sp1lo0, "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        bgpup1 = self.sp1.verifyBGPPeerState(self.vr7lo0)
        self.step.genInfo("The value: %s" % bgpup1)
        if bgpup1 == 1:
            self.step.genInfo(' == SP1 Lan2 Ibgp with VR7 is UP.')
        else:
            self.step.genInfo('== SP1 Lan2 Ibgp with VR7 is NOT up. ==')
            assert_equal(bgpup1, '1')

            ############################################

        self.step.genStep(" VR7 config static route %s " % self.static1)
        self.vr2cli = ["config t", ("ip route %s 255.255.255.255 %s") % (self.static1, self.tga4_eth1), "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" VR7 config prefix-list bmhreg.  ")
        self.vr2cli = ["config t", "ip prefix-list bmhreg permit %s" % self.static1_32, "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" VR7 config route-map bmhreg. ")
        self.vr2cli = ["config t", "route-map bmhreg permit", "match ip address prefix-list bmhreg", "set metric 25",
                       "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

        self.step.genStep(" VR7 redistribute static route %s into bgp" % self.static1)
        self.vr2cli = ["config t", "router bgp 120", "neighbor %s route-map bmhreg out" % self.sp1_lan2,
                       "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

            ###############################################

        self.step.genStep(" Check SP1 has %s route. " % self.static1_32)
        self.SP1_has_THE_route(self.static1_32)

        self.step.genStep(" Check SP1 %s via correct source .")
        self.s1 = 0
        for x in range(10):
            if self.s1 != 1:
                time.sleep(5)
                self.r1 = self.sp1.get_route_local_EBGP_IBGP_source_subnetDump(self.static1_32)
                self.step.genInfo(self.r1)
                if self.r1 == self.vr7lo0:
                    self.step.genInfo(" %s is learned from %s - correct. " % (self.static1, self.tga4_eth1))
                    self.s1 = 1
                else:
                    self.step.genInfo(" %s is not from correct source. " % self.static1)
                    self.s1 = 0
                    # raise AssertionError(" <redacted-ip> is not from correct source. ")

        if self.s1 == 0:
            self.step.genInfo((" " + lab_credentials.get('ip_0013') + " is not from correct source . "))
            raise AssertionError((" " + lab_credentials.get('ip_0013') + " is not from correct source . "))

        self.step.genStep(" Check SP1 %s forward out correct interface .")
        self.r1 = self.sp1.Show_SubnetDebug_LookupRoute(self.static1)
        self.step.genInfo(self.r1)
        if self.r1["intf"] == 'lan2':
            self.step.genInfo(" %s is forwarding correct interface %s. " % (self.static1, self.r1))
        else:
            self.step.genInfo(" %s is forwarding interface %s - not correct. " % (self.static1, self.r1))
            raise AssertionError((" " + lab_credentials.get('ip_0013') + " is forwarding interface not lan2. "))

            ##################################################

        self.step.genStep(" Check SP2 has %s route. " % self.static1_32)
        self.SP2_has_THE_route(self.static1_32)

        self.step.genStep((" Check SP2 " + lab_credentials.get('ip_0013') + "/32 has LRN_SPS which is subnet share-remote BGP."))
        self.flag = self.sp2.get_flags_subnetDump(self.static1_32)
        m1 = re.search(r'LRN_SPS', self.flag)
        if m1 != None:
            self.step.genInfo(("SP2 " + lab_credentials.get('ip_0013') + "/32 has LRN_SPS, so AD is 20. "))
        else:
            raise AssertionError((" Sp2 " + lab_credentials.get('ip_0013') + "/32 does not have LRN_SPS, AD is not 20. "))

    def tearDown(self):
        # self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        self.delete_Overlay()
        self.out1 = self.spsessions[0].execute('no bgp neighbor %s ' % self.vrc16_g4)
        self.out1 = self.spsessions[0].execute('no bgp neighbor %s ' % self.vra6_g5)
        self.ospfc = ['no bgp neighbor %s ' % self.vr2lo0, 'no bgp neighbor %s ' % self.vr7lo0,
                      'no bgp neighbor %s ' % self.vrc16_g4, 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ospf interface lan2', 'no ospf interface lan0', 'ospf disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no subnet %s nexthop %s' % (self.tga1Eth1_with_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no subnet %s nexthop %s' % (self.tga4Eth1_with_zero, self.vra7_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no subnet %s nexthop %s' % (self.wanem3Eth3_with_zero, self.vra7_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /32 %s' % (self.vr2lo0, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /32 %s' % (self.vr7lo0, self.vra7_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.Delete_SP1_lo0()

        self.step.genStep(" SP1 disable subnet share bgp routes. ")
        if not self.beyond_821x:
            self.ospfc = ['system auto-subnet bgp-redistribute enable']
        else:
            self.ospfc = ['rtmap custom_rtmap_to_subsh 20 set setstr action:permit']
        self.sp1.config_SP_OSPF(self.ospfc)

        vrc4 = ['config t', 'no router ospf 1', 'no router bgp 120', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', ('no ip route %s 255.255.255.255') % self.static1,
                ('no ip route %s 255.255.255.255') % self.sp1lo0, 'no interface lo0', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router ospf 1', 'no router bgp 120', 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no router bgp 120', ('no ip route %s 255.255.255.255') % self.static1,
                ('no ip route %s 255.255.255.255') % self.sp1lo0, 'no interface lo0', 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no route-map bmhreg', 'no ip prefix-list bmhreg', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc4 = ['config t', 'no route-map bmhreg', 'no ip prefix-list bmhreg', 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
