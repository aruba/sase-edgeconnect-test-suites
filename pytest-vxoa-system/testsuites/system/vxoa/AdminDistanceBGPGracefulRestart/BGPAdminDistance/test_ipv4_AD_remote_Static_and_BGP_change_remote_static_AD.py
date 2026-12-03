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
    pytest.mark.RSLocalBGP2,
    pytest.mark.Group1,
    pytest.mark.remoteStaticLocalBGP1,
    pytest.mark.staticfamily
]
class Test_ipv4_AD_remote_Static_And_BGP_change_remote_static_AD(SystemVxoaAdminDistanceOSPF, FlowsHelpers, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            " SP1 and SP2 has overlay. SP1 has the destination route, one source is from remote Static, the other source is local iBGP. Traffic picks the smaller AD.")
        self.step.genInfo(" Change the smaller AD to a bigger number, traffic goes through the other path.")

        self.vr_names = ["VR3"]
        self.init_internal_subnet = 1

        self.peer_type_keyword = 'pe-router' if not self.beyond_821x else ''

    def test_ipv4_AD_remote_Static_And_BGP_change_remote_static_AD(self):
        self.systemVxoaAdminDistanceOSPFTemp()

        # create static route to self.tga1_eth1 in SP1 and advertize to SP2
        self.step.genStep(" Config static route to %s in SP1 and advertize to SP2. " % self.tga1Eth1_with_zero)
        self.sp1.configStaticRouteOnSP(self.tga1Eth1_with_zero, self.vra2_g2, 'enable', 'disable', 'disable', 6, 0)

        found = 0
        self.step.genStep(" In SP2, check %s is in SP2 . " % self.tga1Eth1_with_zero)
        for x in range(10):
            self.step.genInfo(" ======================================================= ")
            self.step.genInfo('X Vvalue: %s' % x)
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

        # config static route in SP2 ecvc and advertize it to SP1
        self.step.genStep(" Config static route %s in SP2 and advertize it to SP1. " % self.vrb13g3_with_zero)
        self.step.genStep(" The route %s is SUBNET SHARED -Static in SP1." % self.vrb13g3_with_zero)
        self.sp2.configStaticRouteOnSP(self.vrb13g3_with_zero, self.vrb13_g2, 'enable', 'disable', 'disable', 7, 1)

        found = 0
        self.step.genStep(" In SP1, check %s is in SP1 . " % self.vrb13g3_with_zero)
        for x in range(10):
            self.step.genInfo(" ======================================================= ")
            self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.vrb13g3_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s in SP1 subnet route table " % self.vrb13g3_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s in SP1 subnet route table " % self.vrb13g3_with_zero)
        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s in SP1 subnet route table " % self.vrb13g3_with_zero)
            raise AssertionError(" == Not find %s in SP1 subnet route table " % self.vrb13g3_with_zero)

            # Config BGP peer and learn the route in SP1
        self.step.genStep(" Config BGP peer in SP1 Wan1 and VRA3. ")
        self.step.genInfo("Config VRA3 BGP")
        self.vrs[0]['vr_sess'].execute("enable")
        self.vrs[0]['vr_sess'].execute("terminal length 0")
        removeVRBGPOSPF(self.vrs[0]['vr_sess'])

        vrc4 = ['config t', 'no router ospf 1', 'router bgp 1000', 'neighbor %s remote-as 200' % self.sp1_wan1,
                'neighbor %s soft-reconfiguration inbound' % self.sp1_wan1, 'exit', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        self.step.genInfo("Config BGP peer in SP1 and verify the BGP peer is established.")
        self.ospfc = ['bgp disable', 'bgp asn 200',
                      "bgp router-id %s" % self.sprouterid,
                      'bgp neighbor %s remote-as 1000 %s' % (self.vra3_g3, self.peer_type_keyword),
                      'bgp enable']
        if self.beyond_8303:
            self.ospfc.append('bgp neighbor %s type PE-router' % self.vra3_g3)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vra3_g3, 0, 'pe-router')

        bgpup = self.sp1.verifyBGPPeerState(self.vra3_g3)
        if bgpup == 1:
            self.step.genInfo('== SP1 bgp with VRA3 is up. ==')
        else:
            self.step.genInfo('== SP1 bgp with VRA3 is NOT up. ==')
            out2 = self.spsessions[0].execute('show version')
            self.step.genInfo(out2)
            self.sp1 = OSPF_SP_lib(self.spsessions[0], self.sps)
            bgpup = self.sp1.verifyBGPPeerState(self.vra3_g3)
            if bgpup == 1:
                self.step.genInfo(' == SP1 bgp with VRA3 is UP.')
            else:
                self.step.genInfo('== SP1 bgp with VRA3 is NOT up. ==')
                assert_equal(bgpup, '1')

        # Config static route to destination in VRA3 and redistribute to SP1, so it is a BGP route in SP1.
        self.step.genStep(" Config destination in VRA3 and redistribute to SP1, so it is a BGP route in SP1. ")
        vrc4 = ['config t', 'ip route %s 255.255.255.0 %s ' % (self.vrb13g3_zero, self.wanem2_eth1)]
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)
        vrc4 = ['router bgp 1000', 'redistribute static', 'exit', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

            # need to check the BGP destination route is in SP1
        oneyes = twoyes = "no"
        y = 0
        while y < 12:
            time.sleep(5)
            self.step.genInfo(" ================================================ ")
            lst1 = self.sp1.Show_Subnet_Dump_list(self.vrb13g3_with_zero)
            self.step.genInfo(lst1)
            for x in lst1:
                m = re.search(r'LRN_BGP/EBGP', x)
                if m != None:
                    oneyes = 'yes'
                m1 = re.search(r'LRN_SPS', x)
                if m1 != None:
                    twoyes = 'yes'
            if oneyes == 'yes' and twoyes == 'yes':
                y = 100
            else:
                y = y + 1

        if oneyes == "no" or twoyes == "no":
            raise AssertionError(
                " Can not find %s route source is BGP or source is Remote Static or both." % self.vrb13g3_with_zero)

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
        max2, seq2 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.vrb13_g3),
                                                         self.sps[0], self.spip1)
        detailInfo1 = self.flowthings.flow_details_by_SP(max2, seq2, self.sps[0], self.spip1)
        self.step.genInfo('Internet-Internet-SDWAN fabric: %s' % detailInfo1["Internet"]["Internet"]["SDWAN Fabric"])
        # self.step.genInfo('General-Route-Internet flow: %s' % detailInfo1["General"]["Route"]["Internet flow"])
        self.step.genInfo('General-Route-Subnet: %s' % detailInfo1["General"]["Route"]["Subnet"])
        self.step.genInfo('General-Route-Wan routing: %s' % detailInfo1["General"]["Route"]["WAN routing"])
        # sdwan = detailInfo1["Internet"]["Internet"]["SDWAN Fabric"]
        # internetflow = detailInfo1["General"]["Route"]["Internet flow"]
        subnetInfo = detailInfo1["General"]["Route"]["Subnet"]
        wanrouting = detailInfo1["General"]["Route"]["WAN routing"]
        flag1 = 0
        m1 = re.search(r'Non-Local', subnetInfo)
        m2 = re.search(r'%s' % self.ol, wanrouting)

        if m1 != None and m2 != None:
            flag1 = 1
            self.step.genInfo(
                " Traffic go through overlay from SP1 to SP2 by using REMOTE static route which is correct. ")
        else:
            self.step.genInfo(" Traffic is NOT going to SP2 by using REMOTE static route. ")
            assert_equal(flag1, '1')

        self.tgs[0]['tgsess'].execute("killall -9 ping")

        # Change SUBNET SHARED AD value to 30 and check show subnet change subnet shared AD to 30.
        self.step.genStep(" Change subnet shared AD value to 30 and check it to make sure it changes to 30.")
        self.ospfc = ['system admin-distance ebgp 25']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance subnet-shared 30']
        self.sp1.config_SP_OSPF(self.ospfc)
        x = 0
        while x < 11:
            time.sleep(5)
            self.adinfo = self.sp1.new_Admin_Distance_Info()
            self.step.genInfo(self.adinfo)
            if self.adinfo["Sub-Shared"] == "30":
                self.step.genInfo(" value of x : %s" % x)
                self.step.genInfo(" VALUE of Sub-Shared ad: %s " % self.adinfo["Sub-Shared"])
                break
            else:
                x = x + 1
        if x == 11:
            raise AssertionError(" Can not change SP1 subnet shared Admin Distance number to 30. ")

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
        max2, seq2 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.vrb13_g3),
                                                         self.sps[0], self.spip1)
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
        m1 = re.search(r'Non-Local', subnetInfo)
        m2 = re.search(r'pass-through|Passthrough', wanrouting)

        m3 = re.search(r'%s_wan1' % self.vra3_g3, wanrouting)
        if not m3:
            m3 = re.search(r'%s'%self.ol, wanrouting)

        if m1 != None and m2 != None and m3 != None:
            flag1 = 1
            self.step.genInfo(
                " Traffic go through overlay from SP1 to SP2 by using Local eBGP route which is correct. ")
        else:
            self.step.genInfo(" Traffic is NOT going to SP2 by using Local eBGP route. ")
            assert_equal(flag1, '1')

        self.tgs[0]['tgsess'].execute("killall -9 ping")

    def tearDown(self):
        self.cleanup_ping()
        self.cleanup_Overlay()
        self.cleanup_static_routes_from_SP()

        vrc4 = ['config t', 'no router bgp 1000', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        self.ospfc = ['no bgp asn 200', ' no bgp neighbor %s ' % self.vra3_g3, 'bgp disable']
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
