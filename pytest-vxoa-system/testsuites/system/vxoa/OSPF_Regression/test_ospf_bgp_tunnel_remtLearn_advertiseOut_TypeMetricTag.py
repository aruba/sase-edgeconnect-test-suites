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
from conftest import assert_equal
import pdb
import re
import pprint
import time


pytestmark = [
    pytest.mark.ospf_bgp_tunnel_rmtLearn_advertiseOut_TypeMetricTagRegTB,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.firsth
]
class TestOspf_BGP_Tunnel_remtLearn_AdverOut_TypeMetricTagRegTB(TestCase):
    """ 
    VXOA-40230: Inline Router Mode OSPF & BGP Mixed Environment: Verify functionaltiy of Redistribute BGP routes to OSPF & Redistribute OSPF routes to BGP
    author: cchao
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.step.genInfo(" TestCase: ospf_bgp_tunnel_remtLearn_advertiseOut_TypeMetricTag.py ")
        # self.step.genInfo(" VR2 has BGP peer with SP1. VR2 has static route <redacted-ip> with tag and <redacted-ip> with no tag redistribute to BGP." )
        # self.step.genInfo(" SP1 learns bgp route <redacted-ip> and <redacted-ip> both no tag. SP2 learns these routes through tunnel." )
        self.step.genInfo(" SP2 learns SP1 wan1 through tunnel.")
        self.step.genInfo(
            " SP2 advertise out SP1 wan1 to its ospf neighbor with type E1, configed metric plus 1 and configed tag number. ")
        self.step.genInfo(" VRC1 has SP1 wan1 type E1, configed metric plus 1 number and configed tag number. ")
        # ECV
        self.sp_name = ['ECVA', 'ECVB']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
            print(" *** *** *** ")
            print(self.sps[0])
            print(" *** *** *** ")
            # print self.sps[1]
        # pdb.set_trace()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sp1 = OSPF_SP_lib(self.spsessions[0], self.sps)
        self.sp2 = OSPF_SP_lib(self.spsessions[1], self.sps)

        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp1_lan0 = self.tb_params['ecva-lan0-ip']
        print("sp1_lan0 = %s" % self.sp1_lan0)
        self.sp1_lan1 = self.tb_params['ecva-lan1-ip']
        print("sp1_lan1 = %s " % self.sp1_lan1)
        self.sp1_wan0 = self.tb_params['ecva-wan0-ip']
        print("sp1_wan0 = %s " % self.sp1_wan0)
        self.sp1_wan1 = self.tb_params['ecva-wan1-ip']
        print("sp1_wan1 = %s " % self.sp1_wan1)

        self.vra1_g1 = self.tb_params['VR1-g1']
        print("vra1_g1 = %s " % self.vra1_g1)
        self.vra1_g2 = self.tb_params['VR1-g2']
        print("vra1_g2 = %s " % self.vra1_g2)

        self.vra2_g1 = self.tb_params['VR2-g1']
        print("vra2_g1 = %s " % self.vra2_g1)
        self.vra2_g2 = self.tb_params['VR2-g2']
        print("vra2_g2 = %s " % self.vra2_g2)

        self.vra7_g1 = self.tb_params['VR7-g1']
        print("vra7_g1 = %s " % self.vra7_g1)
        self.vra7_g2 = self.tb_params['VR7-g2']
        print("vra7_g2 = %s " % self.vra7_g2)

        self.vra8_g1 = self.tb_params['VR8-g1']
        print("vra8_g1 = %s " % self.vra8_g1)
        self.vra8_g2 = self.tb_params['VR8-g2']
        print("vra8_g2 = %s " % self.vra8_g2)

        self.lan0, self.lan0_zero = self.sp1.SPNetwork(self.tb_params['ecva-lan0-ip'])
        self.lan1, self.lan1_zero = self.sp1.SPNetwork(self.tb_params['ecva-lan1-ip'])
        self.wan0, self.wan0_zero = self.sp1.SPNetwork(self.tb_params['ecva-wan0-ip'])
        self.wan1, self.wan1_zero = self.sp1.SPNetwork(self.tb_params['ecva-wan1-ip'])
        self.sprouterid = self.lan0 + '.100'

        self.sp2_lan0 = self.tb_params['ecvb-lan0-ip']
        print("self.sp2_lan0 = %s " % self.sp2_lan0)
        self.sp2_lan1 = self.tb_params['ecvb-lan1-ip']
        print("self.sp2_lan1 = %s " % self.sp2_lan1)
        self.sp2_wan0 = self.tb_params['ecvb-wan0-ip']
        print("self.sp2_wan0 = %s " % self.sp2_wan0)
        self.sp2_wan1 = self.tb_params['ecvb-wan1-ip']
        print("self.sp2_wan1 = %s " % self.sp2_wan1)

        self.sp2lan0, self.sp2lan0_zero = self.sp2.SPNetwork(self.tb_params['ecvb-lan0-ip'])
        self.sp2routerid = self.sp2lan0 + '.100'

        self.vrc2_g1 = self.tb_params['VR3-g1']
        print("vrc2_g1 = %s " % self.vrc2_g1)
        self.vrc2_g2 = self.tb_params['VR3-g2']
        print("vrc2_g2 = %s " % self.vrc2_g2)
        self.vrc2_g3 = self.tb_params['VR3-g3']
        print("vrc2_g3 = %s " % self.vrc2_g3)

        self.vrc3_g1 = self.tb_params['VR4-g1']
        print("vrc3_g1 = %s " % self.vrc3_g1)
        self.vrc4_g1 = self.tb_params['VR8-g1']
        print("vrc4_g1 = %s " % self.vrc4_g1)

        self.vra1_g3 = self.tb_params['VR1-g2']
        print("self.vra1_g3 = %s " % self.vra1_g3)
        self.vra2_g3 = self.tb_params['VR2-g2']
        print("self.vra2_g3 = %s " % self.vra2_g3)
        self.tga1_eth1 = self.tb_params['ospfreg-tga1']
        print("self.tga1_eth1 = %s " % self.tga1_eth1)
        self.tga2_eth1 = self.tb_params['ospfreg-tga2']
        print("self.tga2_eth1 = %s " % self.tga2_eth1)

        # VR1
        testbed = unittest_globals.UnitTestGlobals.getTestbed()
        vrs = testbed.VRs()
        print("   %%%   ")
        pp = pprint.PrettyPrinter(indent=4)
        pp.pprint(vrs)
        print("   %%%   ")
        IpAddr1 = vrs[0]['mgmt_addr']
        self.step.genInfo(" The VR1 telnet ip: %s " % IpAddr1)
        UserName1 = vrs[0]['login']
        PassWord1 = vrs[0]['password']
        Port1 = 23
        self.cVR1 = TelnetTools(IpAddr1, UserName1, PassWord1, Port1)
        self.vr1 = OSPF_VR_lib()
        self.vrnum1 = self.vr1.getVRNum(vrs[0]['name'])
        self.cVR1.TelnetOpen()
        self.cVR1.TelnetCommand('terminal length 0')
        self.vr1RouterId = '100.1.1.' + self.vrnum1
        print(" self.vr1RouterId : %s" % self.vr1RouterId)

        # VRC1
        count = len(vrs)
        for x in range(int(count)):
            if vrs[x]['name'] == 'VR3':
                IpAddrVRC1 = vrs[x]['mgmt_addr']
                UserNameVRC1 = vrs[x]['login']
                PassWordVRC1 = vrs[x]['password']
        Port2 = 23
        self.step.genInfo(" The VRC1/VR3 telnet ip : %s" % IpAddrVRC1)
        self.cVRC1 = TelnetTools(IpAddrVRC1, UserNameVRC1, PassWordVRC1, Port2)
        self.vrc1 = OSPF_VR_lib()
        self.vrc1num = self.vrc1.getVRNum(vrs[2]['name'])
        self.cVRC1.TelnetOpen()
        self.cVRC1.TelnetCommand('terminal length 0')
        self.vrc1RouterId = '100.1.3.' + self.vrc1num
        print(" self.vrc1RouterId : %s" % self.vrc1RouterId)

        # VR2
        # pdb.set_trace()
        IpAddr2 = vrs[1]['mgmt_addr']
        UserName2 = vrs[1]['login']
        PassWord2 = vrs[1]['password']
        Port2 = 23
        self.step.genInfo(" The VR2 telnet ip: %s " % IpAddr2)
        self.cVR2 = TelnetTools(IpAddr2, UserName2, PassWord2, Port2)
        self.vr2 = OSPF_VR_lib()
        self.vrnum2 = self.vr2.getVRNum(vrs[1]['name'])
        self.cVR2.TelnetOpen()
        self.cVR2.TelnetCommand('terminal length 0')
        self.vr2RouterId = '100.1.1.' + self.vrnum2

        self.vxoa_version = getApplianceVersion(self.spsessions[0], "full")
        self.version821 = self.vxoa_version.startswith('8.2.1')
        self.beyond821 = compareApplianceVersion(self.spsessions[0], "8.2.1")

    def test_ospf_bgp_Tunnel_rmtLearn_advertiseOut_TypeMetricTag(self):
        self.step.genStep(" Building tunnel between SP1 and SP2.")
        tunnelCliCommand(self.spsessions[0], 'test1', self.sp1_wan0, self.sp2_wan0)
        tunnelCliCommand(self.spsessions[1], 'test2', self.sp2_wan0, self.sp1_wan0)
        flag = self.sp1.LoopChkTunnelOper('test1')
        if flag == "Up":
            self.step.genInfo("Tunnel from SP1 to SP2 is UP.")
        else:
            self.step.genInfo("Tunnel from SP1 to SP2 is DOWN.")
            assert_equal(flag, 'Up')
        flag = self.sp2.LoopChkTunnelOper('test2')
        if flag == "Up":
            self.step.genInfo("Tunnel from SP2 to SP1 is UP.")
        else:
            self.step.genInfo("Tunnel from SP2 to SP1 is DOWN.")
            assert_equal(flag, 'Up')

        if self.beyond821:
            self.step.genStep(" Config SP redistribute ospf,bgp routes to peer.")
            self.sp1.createRoutemapSub(self.sps[0], self.drive_data["rtmapname"][0], map_type="subshare-out",
                                       action="permit")
            self.sp2.createRoutemapSub(self.sps[1], self.drive_data["rtmapname"][0], map_type="subshare-out",
                                       action="permit")
            self.spsessions[0].execute('system auto-subnet route-map %s outbound' % self.drive_data["rtmapname"][0])
            self.spsessions[1].execute('system auto-subnet route-map %s outbound' % self.drive_data["rtmapname"][0])

        self.step.genStep("Config VR2 BGP")
        vrc2 = ['config t', 'no router ospf 1', 'router bgp 100', 'neighbor %s remote-as 200' % self.sp1_lan1,
                'neighbor %s soft-reconfiguration inbound' % self.sp1_lan1, 'exit', 'exit']
        for x in vrc2:
            ret = self.cVR2.TelnetCommand(x)
            print(ret)

        self.step.genStep("Config SP1 bgp on lan1.")
        if self.beyond821:
            self.ospfc = ['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'bgp asn 200',
                          'bgp neighbor %s remote-as 100' % self.vra2_g1,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.vra2_g1,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.vra2_g1,
                          'bgp enable']

        else:
            self.ospfc = ['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'bgp asn 200',
                          'bgp neighbor %s remote-as 100 branch' % self.vra2_g1, 'bgp enable']

        self.sp1.config_SP_OSPF(self.ospfc)
        bgpup = self.sp1.ChkBGPState(self.vra2_g1)
        if bgpup == 1:
            self.step.genInfo('== SP1 bgp with VR2 is up. ==')
        else:
            self.step.genInfo('== SP1 bgp with VR2 is NOT up. ==')
            self.spsessions[0] = self.__rebootSP(self.spsessions[0])
            out2 = self.spsessions[0].execute('show version')
            self.step.genInfo(out2)
            self.sp1 = OSPF_SP_lib(self.spsessions[0], self.sps)
            bgpup = self.sp1.ChkBGPState(self.vra2_g1)
            if bgpup == 1:
                self.step.genInfo(' == SP1 bgp with VR2 is UP.')
            else:
                self.step.genInfo('== SP1 bgp with VR2 is NOT up. ==')
                assert_equal(bgpup, '1')

        self.step.genStep((" VR2 Config " + lab_credentials.get('ip_0145') + " tag 1231 route and " + lab_credentials.get('ip_0146') + " no tag route in VR2 "))
        vrc1 = ['config t', ('ip route ' + lab_credentials.get('ip_0145') + ' 255.255.255.255 %s tag 4111') % self.tga2_eth1,
                ('ip route ' + lab_credentials.get('ip_0146') + ' 255.255.255.255 %s') % self.tga2_eth1, 'router bgp 100', 'redistribute static', 'exit',
                'exit']
        for x in vrc1:
            ret = self.cVR2.TelnetCommand(x)
            print(ret)

        self.step.genStep((" Check " + lab_credentials.get('ip_0145') + " is in SP1. "))
        flag = self.sp1.SPRoute((lab_credentials.get('ip_0145') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0145') + "/32 in SP1 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0145') + "/32 in SP1 show subnet. == "))
            assert_equal(flag, '1')

        self.step.genStep((" Check " + lab_credentials.get('ip_0145') + " is in SP1 with no tag. "))
        notag = self.sp1.ChkTag((lab_credentials.get('ip_0145') + '/32'))
        self.step.genInfo('\n\n')
        if notag == '0':
            self.step.genInfo((" SP1 route " + lab_credentials.get('ip_0145') + " has no tag. "))
        else:
            self.step.genInfo((" SP1 route " + lab_credentials.get('ip_0145') + " has tag number : %s") % notag)
            assert_equal(notag, '0')

        self.step.genStep((" Check " + lab_credentials.get('ip_0146') + " is in SP1. "))
        flag = self.sp1.SPRoute((lab_credentials.get('ip_0146') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0146') + "/32 in SP1 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0146') + "/32 in SP1 show subnet. == "))
            assert_equal(flag, '1')

        self.step.genStep(" SP1 config redistribute BGP to tunnel. ")
        self.ospfc = ['system auto-subnet bgp-redistribute enable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep((" Check " + lab_credentials.get('ip_0145') + " is in SP2. "))
        flag = self.sp2.SPRoute((lab_credentials.get('ip_0145') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0145') + "/32 in SP2 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0145') + "/32 in SP2 show subnet. == "))
            assert_equal(flag, '1')

        self.step.genStep((" Check " + lab_credentials.get('ip_0145') + " is in SP2 with no tag. "))
        notag = self.sp2.ChkTag((lab_credentials.get('ip_0145') + '/32'))
        self.step.genInfo('\n\n')
        if notag == '0':
            self.step.genInfo((" SP2 route " + lab_credentials.get('ip_0145') + " has no tag. "))
        else:
            self.step.genInfo((" SP2 route " + lab_credentials.get('ip_0145') + " has tag number : %s") % notag)
            assert_equal(notag, '0')

        self.step.genStep((" Check " + lab_credentials.get('ip_0146') + " is in SP2. "))
        flag = self.sp2.SPRoute((lab_credentials.get('ip_0146') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0146') + "/32 in SP2 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0146') + "/32 in SP2 show subnet. == "))
            assert_equal(flag, '1')

        self.step.genStep(" In VRC1, config ospf area 0. ")
        vrc1 = ['config t', 'no router ospf 1', 'router ospf 1', 'router-id %s' % self.vrc1RouterId,
                ('network %s 0.0.0.255 area 0') % self.sp2lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret = self.cVRC1.TelnetCommand(x)
            print(ret)
        self.step.genStep(" In SP2, config ospf area 0. ")
        self.ospfc = ['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sp2routerid, 'ospf interface lan0',
                      'ospf enable']
        self.sp2.config_SP_OSPF(self.ospfc)

        self.step.genStep("Verify SP2, VRC1 ospf is established ")
        self.isup = self.sp2.ChkOSPFNeighbor_State_Loop(self.vrc1RouterId)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vrc1RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vrc1RouterId)
            assert_equal(self.isup, 'yes')

        self.step.genStep("Verify SP2, advertise out subnet share to ospf with type E1.")
        if self.beyond821:
            self.sp2.createRoutemapOSPF(self.sps[1], self.drive_data["rtmapname"][1], map_type="ospf-out",
                                        src_proto="subshare", ospf_tag="9080", metric="89", ospf_rtype="1",
                                        action="permit")
            self.spsessions[1].execute('ospf redistribute route-map %s outbound' % self.drive_data["rtmapname"][1])
        else:
            self.ospfc = ['ospf redistribute subnet-shared', 'ospf redistribute route-type shared 1',
                          'ospf redistribute route-tag shared 9080', 'ospf redistribute metric shared 89']
            self.sp2.config_SP_OSPF(self.ospfc)

        self.step.genStep(("Verify VRC1, has ospf route " + lab_credentials.get('ip_0145') + " with type E1."))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVRC1.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vrc1.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0145') + '/32'):
                    if type1[x]['Type'] == 'Ext1':
                        self.step.genInfo((' == VRC1 route ' + lab_credentials.get('ip_0145') + ' type E1. == '))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VRC1 route ' + lab_credentials.get('ip_0145') + ' type is NOT E1. =='))
                        assert_equal(type1[x]['Type'], 'Ext1')
            if flag1 == 1:
                break
            else:
                count += 1

        self.step.genStep(("Verify VRC1, has ospf route " + lab_credentials.get('ip_0145') + " with metric 90."))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVRC1.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vrc1.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0145') + '/32'):
                    if type1[x]['Cost'] == '90':
                        self.step.genInfo((' == VRC1 route ' + lab_credentials.get('ip_0145') + ' metric 90. == '))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VRC1 route ' + lab_credentials.get('ip_0145') + ' metric is NOT 90. =='))
                        assert_equal(type1[x]['Cost'], '90')
            if flag1 == 1:
                break
            else:
                count += 1

        self.step.genStep(("Verify VRC1 " + lab_credentials.get('ip_0145') + "/32 has original tag number. "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVRC1.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vrc1.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0145') + '/32'):
                    if type1[x]['tag'] == '9080':
                        self.step.genInfo((' == VRC1 route ' + lab_credentials.get('ip_0145') + ' tag original number 9080. =='))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VRC1 route ' + lab_credentials.get('ip_0145') + ' tag is NOT 9080. =='))
                        self.step.genInfo((' VRC1 route ' + lab_credentials.get('ip_0145') + ' : %s ') % type1[x]['tag'])
                        assert_equal(type1[x]['tag'], '9080')
            if flag1 == 1:
                break
            else:
                count += 1
                self.step.genInfo((" The count for finding " + lab_credentials.get('ip_0145') + " original tag num: %s ") % count)

        self.step.genStep(("Verify VRC1, has ospf route " + lab_credentials.get('ip_0146') + " with type E1."))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVRC1.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vrc1.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0146') + '/32'):
                    if type1[x]['Type'] == 'Ext1':
                        self.step.genInfo((' == VRC1 route ' + lab_credentials.get('ip_0146') + ' type E1. == '))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VRC1 route ' + lab_credentials.get('ip_0146') + ' type is NOT E1. =='))
                        assert_equal(type1[x]['Type'], 'Ext1')
            if flag1 == 1:
                break
            else:
                count += 1

        self.step.genStep(("Verify VRC1, has ospf route " + lab_credentials.get('ip_0146') + " with metric 90."))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVRC1.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vrc1.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0146') + '/32'):
                    if type1[x]['Cost'] == '90':
                        self.step.genInfo((' == VRC1 route ' + lab_credentials.get('ip_0146') + ' metric 90. == '))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VRC1 route ' + lab_credentials.get('ip_0146') + ' metric is NOT 90. =='))
                        assert_equal(type1[x]['Cost'], '90')
            if flag1 == 1:
                break
            else:
                count += 1

        self.step.genStep(("Verify VRC1 " + lab_credentials.get('ip_0146') + "/32 has original tag number. "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVRC1.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vrc1.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0146') + '/32'):
                    if type1[x]['tag'] == '9080':
                        self.step.genInfo((' == VRC1 route ' + lab_credentials.get('ip_0146') + ' tag original number 9080. =='))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VRC1 route ' + lab_credentials.get('ip_0146') + ' tag is NOT 9080. =='))
                        self.step.genInfo((' VRC1 route ' + lab_credentials.get('ip_0146') + ' : %s ') % type1[x]['tag'])
                        assert_equal(type1[x]['tag'], '9080')
            if flag1 == 1:
                break
            else:
                count += 1
                self.step.genInfo((" The count for finding " + lab_credentials.get('ip_0146') + " original tag num: %s ") % count)

    def __rebootSP(self, sphandle):
        self.spsessions[0] = sphandle
        self.spsessions[0].execute('config t')
        self.spsessions[0].execute('write mem')
        time.sleep(2)
        self.spsessions[0].execute('reboot')
        self.step.genInfo(" Waiting SP1 rebooting .... ")
        time.sleep(120)
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        out2 = self.spsessions[0].execute('show version')
        self.step.genInfo(out2)
        return self.spsessions[0]

    def tearDown(self):
        if self.beyond821:
            self.sp1.delRoutemap(self.spsessions[0])
            self.sp2.delRoutemap(self.spsessions[1])
        deleteTunnel(self.spsessions)
        ret = self.cVR2.TelnetList(['config t', 'no router bgp 100', 'exit'])
        self.ospfc = ['system auto-subnet bgp-redistribute disable', 'no bgp asn 200',
                      'no bgp neighbor %s' % self.vra2_g1, 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['ospf redistribute metric shared 0', 'ospf redistribute route-tag shared 0',
                      'ospf redistribute route-type shared 2', 'no ospf redistribute subnet-shared',
                      'no ospf interface lan0']
        self.sp2.config_SP_OSPF(self.ospfc)
        ret = self.cVRC1.TelnetList(['config t', 'no router ospf 1', 'exit'])
        self.cVR1.TelnetClose()
        self.cVR2.TelnetClose()
        self.cVRC1.TelnetClose()
        self.spsessions[0].close()
        self.spsessions[1].close()
