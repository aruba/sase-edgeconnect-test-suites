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
    pytest.mark.systemtest_vxoa_admin_distance_common,
    pytest.mark.multiInterfaceDown,
    pytest.mark.MGp
]
class Test_ipv4_ADz_eBGP_eBGP_advertise_bestBGP_interfaceAdminDown_OSPF_eEBGP(SystemVxoaAdminDistanceOSPF, FlowsHelpers, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: " )
        self.step.genInfo(" SP2 has 10.21.79/24 with ospf source and eBGP source and static source.")

        self.vr_names = ["VR12", "VR11", "VR15", "VR13"]
        self.init_internal_subnet = 1

        self.vrlib = OSPF_VR_lib()

    def test_ipv4_ADz_eBGP_eBGP_advertise_bestBGP_interfaceAdminDown(self):
        self.systemVxoaAdminDistanceOSPFTemp()

        # add static route to self.wanem2_eth1
        self.sp1.configStaticRouteOnSP(self.wanem2Eth1_with_zero, self.vra3_g3, 'enable', 'disable', 'disable', 5, 0)
        # create static route to self.tga1_eth1 in SP1 and advertize to SP2
        self.sp1.configStaticRouteOnSP(self.tga1Eth1_with_zero, self.vra2_g2, 'enable', 'disable', 'disable', 6, 0)

        found = 0
        self.step.genStep(" In SP2, check %s is in SP2 . " % self.tga1Eth1_with_zero)
        for x in range(10):
            self.step.genInfo(" ======================================================= ")
            self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp2.Show_Subnet_Dump(self.tga1Eth1_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s in SP2 subnet route table " % self.tga1Eth1_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s in SP2 subnet route table " % self.tga1Eth1_with_zero)
        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s in SP2 subnet route table " % self.tga1Eth1_with_zero)
            raise AssertionError(" == Not find %s in SP2 subnet route table " % self.tga1Eth1_with_zero)

            # Config eBGP peer and learn the route in SP2 Wan1 with VRB12
        self.step.genStep(" Config eBGP peer in SP2 Wan1 and VRB12. ")
        self.step.genInfo("Config VRB12 eBGP")
        self.vrs[0]['vr_sess'].execute("enable")
        self.vrs[0]['vr_sess'].execute("terminal length 0")
        removeVRBGPOSPF(self.vrs[0]['vr_sess'])

        vrc1 = ['config t', 'no router ospf 1', 'router bgp 1000', 'router-id %s' % self.vrb12routerid,
                'neighbor %s remote-as 100' % self.sp2_wan1, 'neighbor %s soft-reconfiguration inbound' % self.sp2_wan1,
                'redistribute static', 'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

        vrc2 = ['config t', 'ip route %s 255.255.255.0 %s' % (self.vrb13g3_zero, self.wanem2_eth2), 'exit']
        for x in vrc2:
            self.vrs[0]['vr_sess'].execute(x)

        # Config eBGP peer and learn the route in SP2 Wan1 with VRB12
        self.step.genInfo("Config eBGP peer in SP2 wan1 and verify the eBGP peer is established with VRB12.")
        self.ospfc = ['bgp disable', 'ospf disable', 'bgp asn 100', 'bgp router-id %s' % self.sp2routerid,
                      'bgp neighbor %s remote-as 1000 %s' % (self.vrb12_g3, self.peer_type_keyword), 'bgp enable']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.sp2.configRouteMapOnSP(self.vrb12_g3, 1)

        self.step.genStep("Verify SP2, VRB12 eBGP is established ")
        bgpup = self.sp2.verifyBGPPeerState(self.vrb12_g3)
        if bgpup == 1:
            self.step.genInfo(' == SP2 ebgp with VRB12 is UP.')
        else:
            self.step.genInfo('== SP2 ebgp with VRB12 is NOT up. ==')
            assert_equal(bgpup, '1')

            # Config eBGP on SP2 Lan0 with VRB11
        self.step.genStep(" Config eBGP on SP2 Lan0 with VRB11 G2. ")
        self.step.genInfo("Config VRB11 eBGP")
        self.vrs[1]['vr_sess'].execute("enable")
        self.vrs[1]['vr_sess'].execute("terminal length 0")
        removeVRBGPOSPF(self.vrs[1]['vr_sess'])

        vrc10 = ['config t', 'router bgp 30', 'neighbor %s remote-as 100' % self.sp2_lan0,
                 'neighbor %s soft-reconfiguration inbound' % self.sp2_lan0, 'exit', 'exit']
        for x in vrc10:
            self.vrs[1]['vr_sess'].execute(x)

        self.step.genInfo("Config eBGP peer in SP2 lan0 and verify the iBGP peer is established with VRB11.")
        self.ospfc = ['bgp disable', 'ospf disable', 'bgp asn 100',
                      "bgp router-id %s" % self.sp2routerid,
                      'bgp neighbor %s remote-as 30 %s' % (self.vrb11_g2, self.peer_type_keyword), 'bgp enable']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.sp2.configRouteMapOnSP(self.vrb11_g2, 1)

        self.step.genStep("Verify SP2, VRB11 iBGP is established ")
        bgpup = self.sp2.verifyBGPPeerState(self.vrb11_g2)
        if bgpup == 1:
            self.step.genInfo(' == SP2 ibgp with VRB11 is UP.')
        else:
            self.step.genInfo('== SP2 ibgp with VRB11 is NOT up. ==')
            assert_equal(bgpup, '1')

        # Config eBGP between VRB11 and VRB13
        self.step.genInfo(
            "Config eBGP peer in VRB11 g4 and VRB13 g4 verify the eBGP peer is established with VRB11 and VRB13.")
        self.step.genInfo("Config VRB13 eBGP")
        self.vrs[3]['vr_sess'].execute("enable")
        self.vrs[3]['vr_sess'].execute("terminal length 0")
        out1 = self.vrs[3]['vr_sess'].execute("show run")
        self.vrs[3]['vr_sess'].execute("config t")
        m1 = re.search(r'router bgp \d+', out1)
        if m1 != None:
            self.step.genInfo("Match BGP")
            self.step.genInfo(m1.group())
            v1 = 'no ' + m1.group()
            self.step.genInfo(v1)
            self.vrs[3]['vr_sess'].execute(v1)
        m2 = re.search(r'router ospf \d+', out1)
        if m2 != None:
            self.step.genInfo("Match OSPF")
            self.step.genInfo(m2.group())
            v2 = 'no ' + m2.group()
            self.step.genInfo(v2)
            self.vrs[3]['vr_sess'].execute(v2)

        vrc10 = ['config t', 'router bgp 20', 'neighbor %s remote-as 30' % self.vrb11_g4,
                 'neighbor %s soft-reconfiguration inbound' % self.vrb11_g4, 'redistribute connect', 'exit', 'exit']
        for x in vrc10:
            self.vrs[3]['vr_sess'].execute(x)

        vrc11 = ['config t', 'router bgp 30', 'neighbor %s remote-as 20' % self.vrb13_g4,
                 'neighbor %s soft-reconfiguration inbound' % self.vrb13_g4, 'exit', 'exit']
        for x in vrc11:
            self.vrs[1]['vr_sess'].execute(x)

        count = 0
        while count < 20:
            time.sleep(5)
            vrb11out = self.vrs[1]['vr_sess'].execute("show ip bgp neighbor %s" % self.vrb13_g4)
            bgpstatus = self.vrlib.ShowIpBgpNeighbor(vrb11out, self.vrb13_g4)
            if bgpstatus == "yes":
                break
            else:
                count = count + 1
        if bgpstatus == "no":
            self.step.genInfo(" BGP neighbor %s is not established. " % self.vrb13_g4)
            raise AssertionError(" BGP neighbor %s is not established. " % self.vrb13_g4)

            # Config SP2 Lan2 OSPF with VRB15
        self.step.genStep(" Config iBGP on SP2 Lan2 with VRB15 G2. ")
        self.step.genInfo("Config VRB15 OSPF")
        self.vrs[2]['vr_sess'].execute("enable")
        self.vrs[2]['vr_sess'].execute("terminal length 0")
        out1 = self.vrs[2]['vr_sess'].execute("show run")
        self.vrs[2]['vr_sess'].execute("config t")
        m1 = re.search(r'router bgp \d+', out1)
        if m1 != None:
            self.step.genInfo("Match BGP")
            self.step.genInfo(m1.group())
            v1 = 'no ' + m1.group()
            self.step.genInfo(v1)
            self.vrs[2]['vr_sess'].execute(v1)
        m2 = re.search(r'router ospf \d+', out1)
        if m2 != None:
            self.step.genInfo("Match OSPF")
            self.step.genInfo(m2.group())
            v2 = 'no ' + m2.group()
            self.step.genInfo(v2)
            self.vrs[2]['vr_sess'].execute(v2)

        vrc1 = ['config t', 'router ospf 1', 'router-id %s' % self.vrb15routerid,
                'network %s 0.0.0.255 area 0.0.0.0' % self.sp2lan2_zero, 'redistribute static', 'exit', 'exit']
        for x in vrc1:
            self.vrs[2]['vr_sess'].execute(x)

        vrc1 = ['config t', 'ip route %s 255.255.255.0 %s' % (self.vrb13g3_zero, self.tgb3_eth1)]
        for x in vrc1:
            self.vrs[2]['vr_sess'].execute(x)

        self.step.genInfo("Config OSPF peer in SP2 lan2 and verify the OSPF peer is established with VRB15.")
        if not self.beyond_821x:
            self.ospfc = [
                "bgp disable",
                "ospf disable",
                "ospf router-id %s" % self.sp2routerid,
                "ospf enable",
                "bgp enable",
                "ospf interface lan2 area 0.0.0.0",
                "no ospf redistribute bgp",
                "no ospf redistribute local",
                "no ospf redistribute subnet-shared"
            ]
        else:
            self.ospfc = [
                "bgp disable",
                "ospf disable",
                "ospf router-id %s" % self.sp2routerid,
                "ospf enable",
                "bgp enable",
                "ospf interface lan2 area 0.0.0.0",
                "rtmap custom_rtmap_to_ospf 10 set setstr action:deny",
                "rtmap custom_rtmap_to_ospf 20 set setstr action:deny",
                "rtmap custom_rtmap_to_ospf 30 set setstr action:deny"
            ]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.step.genStep("Verify SP2, VRB15 OSPF is established ")
        self.isup = self.sp2.ChkOSPFNeighbor_State_Loop(self.vrb15routerid)
        # self.isup = self.sp2.ChkOSPFNeighbor_State_Loop2(3, self.vrb15routerid)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vrb15routerid)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vrb13routerid)
            assert_equal(flagospf, 'yes')

        # Enable advertise ospf, bgp to remote SP1
        if not self.beyond_821x:
            self.ospfc = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable'
            ]
        else:
            self.ospfc = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit'
            ]
        self.sp2.config_SP_OSPF(self.ospfc)

        # Verify SP2 has destination from the other EBGP VRB11 EBGP peer
        oneyes = twoyes = threeyes = "no"
        y = 0
        while y < 12:
            time.sleep(5)
            self.step.genInfo(" ================================================ ")
            lst1 = self.sp2.Show_Subnet_Dump_list(self.vrb13g3_with_zero)
            self.step.genInfo(lst1)
            for x in lst1:
                # m = re.search(r'LRN_SPS', x)
                # if m != None:
                #    oneyes = 'yes'
                # m1 = re.search(r'LRN_BGP/IBGP', x)
                # if m1 != None:
                #    twoyes = 'yes'
                m2 = re.search(r'LRN_OSPF', x)
                if m2 != None:
                    threeyes = 'yes'
            if oneyes == 'yes':
                y = 100
            else:
                y = y + 1

        if threeyes == "no":
            raise AssertionError(" SP2 should have one destination route, it is from EBGP" % self.vrb13g3_with_zero)

            # Check destination routes are in SP1 route table from SP2 OSPF.
        self.step.genStep(" Check SP1 has %s from SP2 OSPF" % self.vrb13_g3)
        oneyes = twoyes = threeyes = "no"
        y = 0
        while y < 12:
            time.sleep(5)
            self.step.genInfo(" ================================================ ")
            lst1 = self.sp1.Show_Subnet_Dump_list(self.vrb13g3_with_zero)
            self.step.genInfo(lst1)
            for x in lst1:
                m = re.search(r'LRN_SPS', x)
                if m != None:
                    oneyes = 'yes'
                # m1 = re.search(r'LRN_BGP/IBGP', x)
                # if m1 != None:
                #    twoyes = 'yes'
                m2 = re.search(r'LRN_OSPF', x)
                if m2 != None:
                    threeyes = 'yes'
            if oneyes == 'yes' and threeyes == 'yes':
                y = 100
            else:
                y = y + 1

        if oneyes == "no" or threeyes == "no":
            raise AssertionError(" SP1 should have one destination route, it is from SP2 OSPF" % self.vrb13g3_with_zero)

            # Interface Admin down
        self.step.genInfo(' Config SP2 lan2 shutdown')
        self.ospfc = ['interface lan2 shutdown']
        self.sp2.config_SP_OSPF(self.ospfc)

        # Verify SP2 has destination from the other EBGP VRB12 EBGP peer
        oneyes = twoyes = threeyes = "no"
        y = 0
        while y < 12:
            time.sleep(5)
            self.step.genInfo(" ================================================ ")
            lst1 = self.sp2.Show_Subnet_Dump_list(self.vrb13g3_with_zero)
            self.step.genInfo(lst1)
            for x in lst1:
                # m = re.search(r'LRN_SPS', x)
                # if m != None:
                #    oneyes = 'yes'
                m1 = re.search(r'%s' % self.vrb12_g3, x)
                if m1 != None:
                    twoyes = 'yes'
                # m2 = re.search(r'LRN_OSPF', x)
                # if m2 != None:
                #    threeyes = 'yes'
            if twoyes == 'yes':
                y = 100
            else:
                y = y + 1

        if twoyes == "no":
            # pass
            raise AssertionError(" SP2 should have one destination route %s, it is from EBGP" % self.vrb13g3_with_zero)

        # Enable advertise ospf, bgp to remote SP1
        if not self.beyond_821x:
            self.ospfc = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable'
            ]
        else:
            self.ospfc = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit'
            ]
        self.sp2.config_SP_OSPF(self.ospfc)

        # Check destination routes are in SP1 route table from SP2 EBGP not OSPF any more.
        self.step.genStep(" Check SP1 has %s from SP2 EBGP" % self.vrb13_g3)
        oneyes = twoyes = threeyes = "no"
        y = 0
        while y < 12:
            time.sleep(5)
            self.step.genInfo(" ================================================ ")
            lst1 = self.sp1.Show_Subnet_Dump_list(self.vrb13g3_with_zero)
            self.step.genInfo(lst1)
            for x in lst1:
                m = re.search(r'LRN_SPS', x)
                if m != None:
                    oneyes = 'yes'
                m1 = re.search(r'LRN_BGP/EBGP', x)
                if m1 != None:
                    twoyes = 'yes'
                # m2 = re.search(r'LRN_OSPF', x)
                # if m2 != None:
                #    threeyes = 'yes'
            if oneyes == 'yes' and twoyes == 'yes':
                y = 100
            else:
                y = y + 1

        if oneyes == "no" or twoyes == "no":
            raise AssertionError(
                " SP1 should have one destination route %s, it is from SP2 OSPF" % self.vrb13g3_with_zero)

        # Need to check SP1 has destination routes are up.
        y = count = 0
        while y < 12:
            time.sleep(5)
            self.step.genInfo(" ================================================ ")
            lst1 = self.sp1.Show_Subnet_Dump_list(self.vrb13g3_with_zero)
            self.step.genInfo(lst1)
            for x in lst1:
                m = re.search(r'UP', x)
                if m != None:
                    count = count + 1
            if count == 1:
                break
            y = y + 1

        if count == 0:
            raise AssertionError(" SP2 destination routes at least one is down." % self.vrb13g3_with_zero)

            # Admin down SP2 wan1 EBGP with VRB12
        self.ospfc = ['interface wan1 shutdown']
        self.sp2.config_SP_OSPF(self.ospfc)

        # Check SP2 has the ebgp from VRB12 because the AS path is shorter than VRB11
        self.step.genStep(" Check SP2 has %s from VRB11 ebgp." % self.vrb13_g3)
        oneyes = twoyes = threeyes = "no"
        y = 0
        while y < 12:
            time.sleep(5)
            self.step.genInfo(" ================================================ ")
            lst1 = self.sp2.Show_Subnet_Dump_list(self.vrb13g3_with_zero)
            self.step.genInfo(lst1)
            for x in lst1:
                m = re.search(r'%s' % self.vrb11_g2, x)
                if m != None:
                    oneyes = 'yes'
                # m1 = re.search(r'LRN_BGP/IBGP', x)
                # if m1 != None:
                #    twoyes = 'yes'
                # m2 = re.search(r'LRN_OSPF', x)
                # if m2 != None:
                #    threeyes = 'yes'
            if oneyes == 'yes':
                y = 100
            else:
                y = y + 1

        if oneyes == "no":
            raise AssertionError(
                " SP2 should have %s from VRB11 ebgp peer, not VRB12 ebgp peer." % self.vrb13g3_with_zero)

            # Check destination routes are in SP1 route table from SP2 EBGP not OSPF any more.
        self.step.genStep(" Check SP1 has %s from SP2 EBGP" % self.vrb13_g3)
        oneyes = twoyes = threeyes = "no"
        y = 0
        while y < 12:
            time.sleep(5)
            self.step.genInfo(" ================================================ ")
            lst1 = self.sp1.Show_Subnet_Dump_list(self.vrb13g3_with_zero)
            self.step.genInfo(lst1)
            for x in lst1:
                m = re.search(r'LRN_SPS', x)
                if m != None:
                    oneyes = 'yes'
                m1 = re.search(r'LRN_BGP/EBGP', x)
                if m1 != None:
                    twoyes = 'yes'
                # m2 = re.search(r'LRN_OSPF', x)
                # if m2 != None:
                #    threeyes = 'yes'
            if oneyes == 'yes' and twoyes == 'yes':
                y = 100
            else:
                y = y + 1

        if oneyes == "no" or twoyes == "no":
            raise AssertionError(" SP1 should have one destination route, it is from SP2 ebgp" % self.vrb13g3_with_zero)

            # ping from tga1
        self.step.genStep(" IN tga1, PING %s " % self.vrb13_g3)
        self.cleanup_ping()
        out1 = self.tgs[0]['tgsess'].execute("nohup ping %s -c 9000 &" % self.vrb13_g3)
        self.step.genInfo(out1)
        m1 = re.search(r'\s\d+', out1)
        if m1 != None:
            realid = m1.group()
            self.step.genInfo("realid: %s" % realid)
        else:
            raise AssertionError(" Can not get tg ping process id. ")

        # Get flow from SP1 and verify it is going through correct path.
        self.flowthings = Flowlib()
        self.step.genStep(" Get the 1st appliace the latest flow id. ")
        max1, seq1 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.vrb13_g3),
                                                         self.sps[0], self.spip1)
        detailInfo1 = self.flowthings.flow_details_by_SP(max1, seq1, self.sps[0], self.spip1)
        self.step.genInfo('Internet-Internet-SDWAN fabric: %s' % detailInfo1["Internet"]["Internet"]["SDWAN Fabric"])
        # self.step.genInfo('General-Route-Internet flow: %s' % detailInfo1["General"]["Route"]["Internet flow"])
        self.step.genInfo('General-Route-Subnet: %s' % detailInfo1["General"]["Route"]["Subnet"])
        self.step.genInfo('General-Route-Wan routing: %s' % detailInfo1["General"]["Route"]["WAN routing"])
        sdwan = detailInfo1["Internet"]["Internet"]["SDWAN Fabric"]
        # internetflow = detailInfo1["General"]["Route"]["Internet flow"]
        subnetInfo = detailInfo1["General"]["Route"]["Subnet"]
        wanrouting = detailInfo1["General"]["Route"]["WAN routing"]
        flag1 = 0
        m1 = re.search(r'_%s' % self.ol, wanrouting)
        m2 = re.search(r'Non-Local', subnetInfo)
        # m1 = re.search(r'pass-through|Passthrough', wanrouting)
        # m2 = re.search(r'nexthop_%s_wan0' % self.vra3_g1, wanrouting)

        if m1 != None and m2 != None:
            flag1 = 1
            self.step.genInfo(
                " Traffic go through overlay from SP1 to SP2 by using LOCAL static route which is correct. ")
        else:
            self.step.genInfo(" Traffic is NOT going to SP2 by using LOCAL static route. ")
            assert_equal(flag1, '1')

        self.tgs[0]['tgsess'].execute("killall -9 ping")

    def tearDown(self):
        self.cleanup_ping()
        self.cleanup_Overlay()
        self.cleanup_static_routes_from_SP()

        vrc4 = ['config t', 'no router bgp 1000', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        self.ospfc = ['no bgp neighbor %s ' % self.vrb12_g3, 'bgp disable']
        self.sp2.config_SP_OSPF(self.ospfc)

        vrc4 = ['config t', 'no router bgp 100', 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        self.ospfc = ['no bgp asn 100', 'no bgp neighbor %s ' % self.vrb13_g2, 'bgp disable']
        self.sp2.config_SP_OSPF(self.ospfc)

        vrc4 = ['config t', 'no router ospf 1', 'exit']
        for x in vrc4:
            self.vrs[2]['vr_sess'].execute(x)

        self.ospfc = ['no ospf interface lan2', 'ospf disable']
        self.sp2.config_SP_OSPF(self.ospfc)

        vrc5 = ['config t', 'no router bgp 30', 'exit']
        for x in vrc5:
            self.vrs[3]['vr_sess'].execute(x)

        self.ospfc = ['no interface lan2 shutdown', 'no interface wan1 shutdown']
        self.sp2.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no system router rtr4 ip %s label' % self.sp2_wan0]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no system router rtr4 ip %s label' % self.sp1_wan0]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no system router rtr5 ip %s label' % self.sp1_wan1]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ospf interface lan0']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['ospf redistribute metric shared 0', 'ospf redistribute route-tag shared 0',
                      'ospf redistribute route-type shared 2', 'no ospf redistribute subnet-shared',
                      'no ospf interface lan0']
        self.sp2.config_SP_OSPF(self.ospfc)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
