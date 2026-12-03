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
    pytest.mark.RSLOSPFOH2,
    pytest.mark.Group1,
    pytest.mark.remoteStaticLocalOSPF1,
    pytest.mark.staticfamily
]
class Test_ipv4_AD_remote_Static_And_OSPF_change_local_OSPF_AD(SystemVxoaAdminDistanceOSPF, FlowsHelpers, TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            " SP1 and SP2 has overlay. SP1 has the destination route, one source is remote static, the other source is OSPF. Traffic picks the smaller AD. ")
        self.step.genInfo(" Change the smaller AD to a bigger number, traffic goes through the other path. ")

        self.vr_names = ["VR3"]
        self.init_internal_subnet = 1

    def test_ipv4_AD_remote_Static_And_OSPF_change_local_OSPF_AD(self):
        self.systemVxoaAdminDistanceOSPFTemp()

        # create static route to self.tga1_eth1 in SP1 and advertize to SP2
        self.step.genStep(" Config static route to %s in SP1 and advertize to SP2. " % self.tga1Eth1_with_zero)
        self.sp1.configStaticRouteOnSP(self.tga1Eth1_with_zero, self.vra2_g2, 'enable', 'disable', 'disable', 6, 0)

        found = 0
        self.step.genStep(" In SP2, check %s is in SP2 . " % self.tga1Eth1_with_zero)
        for x in range(10):
            self.step.genInfo(" ======================================================= ")
            self.step.genInfo('X VALUE: %s' % x)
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

            # Config OSPF peer and learn the route in SP1
        self.step.genStep(" Config OSPF peer in SP1 Wan1 and VRA3. ")
        self.step.genInfo("Config VRA3 OSPF")
        self.vrs[0]['vr_sess'].execute("enable")
        self.vrs[0]['vr_sess'].execute("terminal length 0")
        removeVRBGPOSPF(self.vrs[0]['vr_sess'])

        vrc1 = ['config t', 'no router ospf 1', 'no router bgp 1000', 'router ospf 1',
                'router-id %s' % self.vra3routerid, 'network %s 0.0.0.255 area 0' % self.wan1_zero, 'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

        self.step.genInfo("Config OSPF peer in SP1 and verify the OSPF peer is established.")
        if not self.beyond_821x:
            self.ospfc = [
                "bgp disable",
                "ospf disable",
                "ospf router-id %s" % self.sprouterid,
                "ospf enable",
                "bgp enable",
                "ospf interface wan1 area 0.0.0.0",
                "no ospf redistribute bgp",
                "no ospf redistribute local",
                "no ospf redistribute subnet-shared"
            ]
        else:
            self.ospfc = [
                "bgp disable",
                "ospf disable",
                "ospf router-id %s" % self.sprouterid,
                "ospf enable",
                "bgp enable",
                "ospf interface wan1 area 0.0.0.0",
                "rtmap custom_rtmap_to_ospf 10 set setstr action:deny",
                "rtmap custom_rtmap_to_ospf 20 set setstr action:deny",
                "rtmap custom_rtmap_to_ospf 30 set setstr action:deny"
            ]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.step.genStep("Verify SP1, VRA3 ospf is established ")
        self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vra3routerid)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vra3routerid)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vra3routerid)
            assert_equal(self.isup, 'yes')

            # Config static route to destination in VRA3 and redistribute to SP1, so it is a OSPF route in SP1.
        self.step.genStep(" Config destination in VRA3 and redistribute to SP1, so it is a OSPF route in SP1. ")
        vrc4 = [
            'config t',
            'ip route %s 255.255.255.0 %s ' % (self.vrb13g3_zero, self.wanem2_eth1),
            'router ospf 1',
            'redistribute static',
            'end'
        ]
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

            # need to check the ospf destination route is in SP1
        oneyes = twoyes = "no"
        y = 0
        while y < 12:
            time.sleep(5)
            self.step.genInfo(" ================================================ ")
            lst1 = self.sp1.Show_Subnet_Dump_list(self.vrb13g3_with_zero)
            self.step.genInfo(lst1)
            for x in lst1:
                m = re.search(r'LRN_OSPF', x)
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
            raise AssertionError(" Can not find %s route source is OSPF or source is Local." % self.vrb13g3_with_zero)

        self.step.genInfo(
            " Now SP1 has 2 %s routes, one from remote static, one is from local OSPF peer. Remote Static has AD 10, so traffic will use remote static. ")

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
        sdwan = detailInfo1["Internet"]["Internet"]["SDWAN Fabric"]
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
        m1 = re.search(r'20', subnetInfo)
        m2 = re.search(r'pass-through|Passthrough', wanrouting)
        m3 = re.search(r'%s_wan1' % self.vra3_g3, wanrouting)
        if not m3:
            m3 = re.search(r'%s' % self.ol, wanrouting)

        if m1 != None and m2 != None and m3 != None:
            flag1 = 1
            self.step.genInfo(" Traffic go through overlay from SP1 to SP2 by using BGP route which is correct. ")
        else:
            self.step.genInfo(" Traffic is NOT going to SP2 by using BGP route. ")
            assert_equal(flag1, '1')

        self.tgs[0]['tgsess'].execute("killall -9 ping")

    def tearDown(self):
        self.cleanup_ping()
        self.cleanup_Overlay()
        self.cleanup_static_routes_from_SP()
        vrc4 = ['config t', 'no router ospf 1', 'exit']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        self.ospfc = ['no bgp asn 200', ' no ospf interface wan1', 'ospf disable']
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
