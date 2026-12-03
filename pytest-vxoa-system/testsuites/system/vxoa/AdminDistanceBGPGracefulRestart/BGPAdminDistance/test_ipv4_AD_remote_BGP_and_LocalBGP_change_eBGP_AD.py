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
    pytest.mark.REALrBGPlBGP2,
    pytest.mark.remoteBGPLocalBGP,
    pytest.mark.BGPGp,
    pytest.mark.Group1,
    pytest.mark.ebgpfamily,
    pytest.mark.Test_ipv4_AD_remote_BGP_and_LocalBGP_change_RemoteBGP_AD
]
class Test_ipv4_AD_remote_BGP_and_LocalBGP_change_RemoteBGP_AD(SystemVxoaAdminDistanceOSPF, FlowsHelpers, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.step.genInfo(" SP1 and SP2 has overlay. SP1 has destination route, one source is remote eBGP, the other source is local iBGP. Traffic picks the smaller AD.")
        self.step.genInfo(" Change the smaller AD to a bigger number, traffic goes through the other path.")

        self.vr_names = ["VR3", "VR13"]
        self.init_internal_subnet = 1

    def test_ipv4_AD_remote_BGP_and_LocalBGP_change_RemoteBGP_AD(self):
        self.enableIpslaRule(False)
        self.systemVxoaAdminDistanceOSPFTemp()

        # add static route to self.wanem2_eth1
        self.sp1.configStaticRouteOnSP(self.wanem2Eth1_with_zero, self.vra3_g3, 'enable', 'disable', 'disable', 5, 0)
        # create static route to self.tga1_eth1 in SP1 and advertize to SP2
        self.step.genStep(" Config static route to self.tga1_eth1 in SP1 and advertize to SP2. ")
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

            # Config eBGP peer and learn the route in SP1
        self.step.genStep(" Config eBGP peer in SP1 Wan1 and VRA3. ")
        self.step.genInfo("Config VRA3 eBGP")
        removeVRBGPOSPF(self.vrs[0]['vr_sess'])
        vrc1 = ['config t', 'no router ospf 1', 'router bgp 1000', 'router-id %s' % self.vra3routerid,
                'neighbor %s remote-as 100' % self.sp1_wan1, 'neighbor %s soft-reconfiguration inbound' % self.sp1_wan1,
                'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

        self.step.genInfo("Config eBGP peer in SP1 and verify the eBGP peer is established.")
        self.ospfc = [
            'bgp disable',
            'ospf disable',
            'bgp asn 100',
            'bgp router-id %s' % self.sprouterid,
            'bgp neighbor %s remote-as 1000 %s' % (self.vra3_g3, self.peer_type_keyword),
            'bgp enable'
        ]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vra3_g3, 0)

        self.step.genStep("Verify SP1, VRA3 eBGP is established ")
        bgpup = self.sp1.verifyBGPPeerState(self.vra3_g3)
        if bgpup == 1:
            self.step.genInfo(' == SP1 ebgp with VRA3 is UP.')
        else:
            self.step.genInfo('== SP1 ebgp with VRA3 is NOT up. ==')
            assert_equal(bgpup, '1')

        # Config static route to destination in VRA3 and redistribute to SP1, so it is a eBGP route in SP1.
        self.step.genStep(" Config destination in VRA3 and redistribute to SP1, so it is a eBGP route in SP1. ")
        vrc4 = [
            'config t',
            'ip route %s 255.255.255.0 %s ' % (self.vrb13g3_zero, self.wanem2_eth1),
            'router bgp 1000',
            'redistribute static',
            'exit',
            'exit'
        ]
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        # config eBGP peer between SP2 and VRC1 and SP2 learns the destination route as eBGP and advertize it to SP1
        self.step.genStep(" Config eBGP route %s in SP2 and advertize it to SP1. " % self.vrb13g3_with_zero)
        self.step.genStep(" The route %s is SUBNET SHARED - eBGP route in SP1." % self.vrb13g3_with_zero)
        removeVRBGPOSPF(self.vrs[1]['vr_sess'])

        vrc5 = ['config t', 'no router ospf 1', 'router bgp 2000', 'neighbor %s remote-as 300' % self.sp2_lan1,
                'neighbor %s soft-reconfiguration inbound' % self.sp2_lan1, 'redistribute connect', 'exit', 'exit']
        for x in vrc5:
            self.vrs[1]['vr_sess'].execute(x)

        self.step.genInfo("Config eBGP peer in SP2 and verify the eBGP peer is established.")
        self.ospfc = [
            'bgp disable',
            'bgp asn 300',
            'bgp router-id %s' % self.sp2routerid,
            'bgp neighbor %s remote-as 2000 %s' % (self.vrb13_g2, self.peer_type_keyword),
            'bgp enable'
        ]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.sp2.configRouteMapOnSP(self.vrb13_g2, 1)

        if not self.beyond_821x:
            self.ospfc = ['system auto-subnet bgp-redistribute enable']
        else:
            self.ospfc = ['rtmap custom_rtmap_to_subsh 20 set setstr action:permit']
        self.sp2.config_SP_OSPF(self.ospfc)
        bgpup = self.sp2.verifyBGPPeerState(self.vrb13_g2)
        if bgpup == 1:
            self.step.genInfo('== SP2 ebgp with VRB13 is up. ==')
        else:
            self.step.genInfo('== SP2 ebgp with VRB13 is NOT up. ==')
            out2 = self.spsessions[1].execute('show version')
            self.step.genInfo(out2)
            bgpup = self.sp2.verifyBGPPeerState(self.vrb13_g2)
            if bgpup == 1:
                self.step.genInfo(' == SP2 ebgp with VRB13 is UP.')
            else:
                self.step.genInfo('== SP2 ebgp with VRB13 is NOT up. ==')
                assert_equal(bgpup, '1')

        self.step.genInfo(" In VRB13, config redistribute connect to ebgp, and check SP2 has learned the route.")
        vrc5 = ['config t', 'router bgp 2000', 'redistribute connect', 'exit', 'exit']
        for x in vrc5:
            self.vrs[1]['vr_sess'].execute(x)

            # Check destination route is in SP2 route table.
        found = 0
        self.step.genStep(" Check destination route %s is in SP2 route table" % self.vrb13_g3)
        for x in range(10):
            self.step.genInfo(" ======================================================= ")
            # self.step.genInfo('X VALUE: %s' % x)
            time.sleep(10)
            flag1 = self.sp2.Show_Subnet_Dump(self.vrb13g3_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s in SP2 subnet route table " % self.vrb13g3_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s in SP2 subnet route table " % self.vrb13g3_with_zero)
        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s in SP2 subnet route table " % self.vrb13g3_with_zero)
            raise AssertionError(" == Not find %s in SP2 subnet route table " % self.vrb13g3_with_zero)

            # Check destination route is in SP1 route table.
        self.step.genStep(" Check SP1 has two destination routes %s from two different sources" % self.vrb13_g3)
        self.step.genInfo(" One is local static, one is from SP2, REmote BGP")
        oneyes = twoyes = "no"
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
            if oneyes == 'yes' and twoyes == 'yes':
                y = 100
            else:
                y = y + 1

        if oneyes == "no" or twoyes == "no":
            raise AssertionError(
                " SP1 should have 2 source of destination route, one is local static, one is Remote BGP. Either one or both sources are missing" % self.vrb13g3_with_zero)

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
            if count == 2:
                break
            y = y + 1

        if count == 0 or count == 1:
            raise AssertionError(" SP1 destination routes either one or both are down." % self.vrb13g3_with_zero)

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
        max1, seq1 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.vrb13_g3), self.sps[0], self.spip1)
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
        # m2 = re.search(r'nexthop_%s_wan0' % self.vra3_g3, wanrouting)

        if m1 != None and m2 != None:
            flag1 = 1
            self.step.genInfo(
                " Traffic go through overlay from SP1 to SP2 by using Remote eBGP route which is correct. ")
        else:
            self.step.genInfo(" Traffic is NOT going to SP2 by using Remote eBGP route. ")
            assert_equal(flag1, '1')

        self.tgs[0]['tgsess'].execute("killall -9 ping")

        # Change Local ebgp AD value to 15 and check local ebgp AD change to 15.
        self.step.genStep(" Change local ebgp AD value to 15 and check it to make sure it changes to 15.")
        self.ospfc = ['system admin-distance ebgp 15']
        self.sp1.config_SP_OSPF(self.ospfc)
        x = 0
        while x < 11:
            time.sleep(5)
            self.adinfo = self.sp1.new_Admin_Distance_Info()
            self.step.genInfo(self.adinfo)
            if self.adinfo["EBGP"] == "15":
                # self.step.genInfo(" value of x : %s" % x)
                self.step.genInfo(" Value of EBGP ad: %s " % self.adinfo["EBGP"])
                break
            else:
                x = x + 1
        if x == 11:
            raise AssertionError(" Can not change SP1 EBGP Admin Distance number to 15. ")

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
        max2, seq2 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.vrb13_g3), self.sps[0], self.spip1)
        detailInfo1 = self.flowthings.flow_details_by_SP(max2, seq2, self.sps[0], self.spip1)
        self.step.genInfo('Internet-Internet-SDWAN fabric: %s' % detailInfo1["Internet"]["Internet"]["SDWAN Fabric"])
        # self.step.genInfo('General-Route-Internet flow: %s' % detailInfo1["General"]["Route"]["Internet flow"])
        self.step.genInfo('General-Route-Subnet: %s' % detailInfo1["General"]["Route"]["Subnet"])
        self.step.genInfo('General-Route-Wan routing: %s' % detailInfo1["General"]["Route"]["WAN routing"])
        sdwan = detailInfo1["Internet"]["Internet"]["SDWAN Fabric"]
        # internetflow = detailInfo1["General"]["Route"]["Internet flow"]
        subnetInfo = detailInfo1["General"]["Route"]["Subnet"]
        wanrouting = detailInfo1["General"]["Route"]["WAN routing"]
        flag1 = 0
        # m1 = re.search(r'70', subnetInfo)
        m2 = re.search(r'%s' % self.ol, wanrouting)
        if not m2:
            m2 = re.search(r'nexthop_%s_wan1' % self.vra3_g3, wanrouting)

        """if self.beyond_9200:
            m2 = re.search(r'%s' % self.ol, wanrouting)       # modified as per the fix of VXOA-62085
        else:
            m2 = re.search(r'nexthop_%s_wan1' % self.vra3_g3, wanrouting)
        """
        m3 = re.search(r'pass-through|Passthrough', wanrouting)

        if m2 != None and m3 != None:
            flag1 = 1
            self.step.genInfo(
                " Traffic go through overlay from SP1 to SP2 by using Local eBGP route which is correct. ")
        else:
            self.step.genInfo(" Traffic is NOT going to SP2 by using Local eBGP route. ")
            assert_equal(flag1, '1')

        self.tgs[0]['tgsess'].execute("killall -9 ping")

    def enableIpslaRule(self, enable):
        self.step.genStep("Enable Ipsla Rule: %s." % enable)
        rmt_json = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        rmt_json['enableIpslaRuleOrchestration'] = enable
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, rmt_json)

    def tearDown(self):
        self.cleanup_ping()
        self.cleanup_Overlay()
        self.cleanup_static_routes_from_SP()

        vrc4 = ['config t', 'no router bgp 2000', 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        self.ospfc = ['no bgp asn 300', ' no bgp neighbor %s ' % self.vrb13_g2, 'bgp disable']
        self.sp2.config_SP_OSPF(self.ospfc)

        vrc4 = ['config t', 'no router bgp 1000', 'exit']
        for x in vrc4:
            self.vrs[1]['vr_sess'].execute(x)

        self.ospfc = ['no bgp asn 100', ' no bgp neighbor %s ' % self.vra3_g3, 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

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
