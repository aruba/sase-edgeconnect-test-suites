import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from conftest import assert_equal
import pdb
import re
import pprint
import time


pytestmark = [
    pytest.mark.Vlan_ospfBGP_ospf_advertise_to_BGPRegTB,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.vlanp
]
class TestVlan_ospfBGP_ospf_advertise_to_BGP_RegTB(TestCase):
    """
    VXOA-45745: Verify SP has vlan ospf neighbor, vlan bgp neighbor, SP learns ospf route and redistribute to bgp.
    author: cchao
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.step.genInfo(" TestCase: vlan_ospfBGP_ospf_advertise_to_BGP.py ")
        self.step.genInfo(
            " SP1 lan0 has ospf configed, SP1 lan1 has bGP configed. Check ospf is established and bgp is established. ")
        self.step.genInfo(" SP1 learns ospf routes from vr1, and redistribute out to vr2 as bgp routes. ")
        # ECV
        self.sp_name = ['ECVA']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
            print(" *** *** *** ")
            print(self.sps[0])
            print(" *** *** *** ")
        # pdb.set_trace()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sp1 = OSPF_SP_lib(self.spsessions[0], self.sps)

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

        self.vra3_g1 = self.tb_params['VR3-g1']
        print("vra3_g1 = %s " % self.vra3_g1)
        self.vra3_g2 = self.tb_params['VR3-g2']
        print("vra3_g2 = %s " % self.vra3_g2)
        self.vra3_g3 = self.tb_params['VR3-g3']
        print("vra3_g3 = %s " % self.vra3_g3)

        self.vra4_g1 = self.tb_params['VR4-g1']
        print("vra4_g1 = %s " % self.vra4_g1)
        self.vra4_g2 = self.tb_params['VR4-g2']
        print("vra4_g2 = %s " % self.vra4_g2)
        self.vra4_g3 = self.tb_params['VR4-g3']
        print("vra4_g3 = %s " % self.vra4_g3)

        self.vra5_g1 = self.tb_params['VR5-g1']
        print("vra5_g1 = %s " % self.vra5_g1)
        self.vra5_g2 = self.tb_params['VR5-g2']
        print("vra5_g2 = %s " % self.vra5_g2)

        self.vra6_g1 = self.tb_params['VR6-g1']
        print("vra6_g1 = %s " % self.vra6_g1)
        self.vra6_g2 = self.tb_params['VR6-g2']
        print("vra6_g2 = %s " % self.vra6_g2)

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

        self.vrc2_g1 = self.tb_params['VR4-g1']
        print("vrc2_g1 = %s " % self.vrc2_g1)
        self.vrc2_g2 = self.tb_params['VR4-g2']
        print("vrc2_g2 = %s " % self.vrc2_g2)
        self.vrc2_g3 = self.tb_params['VR4-g3']
        print("vrc2_g3 = %s " % self.vrc2_g3)

        self.vrc3_g1 = self.tb_params['VR7-g1']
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

        # VR3      
        # pdb.set_trace()
        IpAddr3 = vrs[4]['mgmt_addr']
        UserName3 = vrs[4]['login']
        PassWord3 = vrs[4]['password']
        Port3 = 23
        self.step.genInfo(" The VR3 telnet ip: %s " % IpAddr3)
        self.cVR3 = TelnetTools(IpAddr3, UserName3, PassWord3, Port3)
        self.vr3 = OSPF_VR_lib()
        self.vrnum3 = self.vr3.getVRNum(vrs[4]['name'])
        self.cVR3.TelnetOpen()
        self.cVR3.TelnetCommand('terminal length 0')
        self.vr3RouterId = '100.1.1.' + self.vrnum3
        self.vxoa_version = getApplianceVersion(self.spsessions[0], "full")
        self.version821 = self.vxoa_version.startswith('8.2.1')
        self.beyond821 = compareApplianceVersion(self.spsessions[0], "8.2.1")

    def test_Vlan_ospfBGP_ospf_advertise_to_BGPRegTB(self):
        self.step.genStep(" Config VR1 vlan 10 on gig 1. ")
        vrc1 = ['config t', 'interface gig 1', ('no ip address %s 255.255.255.0') % self.vra1_g1, 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR1.TelnetCommand(x)
            print(ret)

        vrc1 = ['config t', 'int gig 1.10', 'encapsulation dot1Q 10', ('ip address %s 255.255.255.0') % self.vra1_g1,
                'exit', 'exit']
        for x in vrc1:
            ret = self.cVR1.TelnetCommand(x)
            print(ret)

        self.step.genStep(" Config ospf in VR1. ")
        vrc1 = ['config t', 'router ospf 1', 'router-id %s' % self.vr1RouterId,
                ('network %s 0.0.0.255 area 0') % self.lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR1.TelnetCommand(x)
            print(ret)

        self.step.genStep(" Config SP1 vlan10 on lan0, it will be lan0.10.")
        self.ospfc = ['no system router rtr1', 'system router rtr1 create interface lan0 lan',
                      'system router rtr1 ip %s /24 nexthop %s vlan 10' % (self.sp1_lan0, self.vra1_g1)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep("Config SP1 ospf area 0")
        self.ospfc = ['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'ospf enable',
                      'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared',
                      ('ospf interface lan0.10 area 0.0.0.0')]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.step.genStep("Verify SP1, VR1 ospf is established ")
        self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr1RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr1RouterId)
            assert_equal(self.isup, 'yes')

        self.step.genStep(" Config VR2 vlan 20 on gig 1. ")
        vrc1 = ['config t', 'interface gig 1', ('no ip address %s 255.255.255.0') % self.vra2_g1, 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR2.TelnetCommand(x)
            print(ret)

        vrc1 = ['config t', 'int gig 1.20', 'encapsulation dot1Q 20', ('ip address %s 255.255.255.0') % self.vra2_g1,
                'exit', 'exit']
        for x in vrc1:
            ret = self.cVR2.TelnetCommand(x)
            print(ret)

        self.step.genStep(" Config BGP in VR2. ")
        vrc1 = ['config t', 'router bgp 100', 'router-id %s' % self.vr2RouterId,
                'neighbor %s remote-as 200' % self.sp1_lan1, 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR2.TelnetCommand(x)
            print(ret)

        self.step.genStep(" Config SP1 vlan20 on lan1, it will be lan1.20.")
        self.ospfc = ['no system router rtr2', 'system router rtr2 create interface lan1 lan',
                      'system router rtr2 ip %s /24 nexthop %s vlan 20' % (self.sp1_lan1, self.vra2_g1)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Config SP1 BGP lan1.20 with VR2. ")
        if self.beyond821:
            self.ospfc = ['bgp disable', 'bgp asn 200', 'bgp neighbor %s remote-as 100' % self.vra2_g1,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_pe inbound' % self.vra2_g1,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_pe outbound' % self.vra2_g1,
                          'bgp enable']
        else:
            self.ospfc = ['bgp disable', 'bgp asn 200', 'bgp neighbor %s remote-as 100 pe-router' % self.vra2_g1,
                          'bgp enable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Check SP1 lan1.20 BGP established with VR2. ")
        bgpup = self.sp1.ChkBGPState(self.vra2_g1)
        if bgpup == 1:
            self.step.genInfo('== SP1 bgp with VR2 is up. ==')
        else:
            self.step.genInfo('== SP1 bgp with VR2 is NOT up. ==')
            self.spsessions[0] = self.__rebootSP(self.spsessions[0])
            self.sp1 = OSPF_SP_lib(self.spsessions[0], self.sps)
            out2 = self.spsessions[0].execute('show version')
            self.step.genInfo(out2)
            bgpup = self.sp1.ChkBGPState(self.vra2_g1)
            if bgpup == 1:
                self.step.genInfo(' == SP1 bgp with VR2 is UP.')
            else:
                self.step.genInfo('== SP1 bgp with VR2 is NOT up. ==')
                assert_equal(bgpup, '1')

        self.step.genStep((" Config VR1 " + lab_credentials.get('ip_0044') + " and " + lab_credentials.get('ip_0045') + " static redistribute to ospf, SP1 will learn them."))
        self.step.genStep((" VR1 Config " + lab_credentials.get('ip_0044') + " tag 1231 route and " + lab_credentials.get('ip_0045') + " no tag route in VR1 "))
        vrc1 = ['config t', ('ip route ' + lab_credentials.get('ip_0044') + ' 255.255.255.255 %s tag 1231') % self.tga1_eth1,
                ('ip route ' + lab_credentials.get('ip_0045') + ' 255.255.255.255 %s') % self.tga1_eth1, 'router ospf 1', 'redistribute static', 'exit',
                'exit']
        for x in vrc1:
            ret = self.cVR1.TelnetCommand(x)
            print(ret)

        self.step.genStep(("Verify SP1 subnet table has " + lab_credentials.get('ip_0044') + "/32. "))
        flag = self.sp1.SPRoute((lab_credentials.get('ip_0044') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0044') + " in SP1 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0044') + " in SP1 show subnet. == "))
            assert_equal(flag, '1')

        self.step.genStep(("Verify SP1 subnet table has " + lab_credentials.get('ip_0045') + "/32. "))
        flag = self.sp1.SPRoute((lab_credentials.get('ip_0045') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0045') + " in SP1 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0045') + " in SP1 show subnet. == "))
            assert_equal(flag, '1')

        self.step.genStep(" Config SP1 redistribute OSPF to BGP.")
        if self.beyond821:
            self.sp1.addRoutemap(self.sps[0], self.drive_data["rtmapname"][4], map_type="bgp-out", prio="10",
                                 src_proto="ospf", action="permit")
        else:
            self.ospfc = ['bgp redistribute ospf']
            self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep((" Check VR2 has bgp " + lab_credentials.get('ip_0044') + " and 1.2.3.2."))
        count = 0
        while count <= 5:
            time.sleep(10)
            ret = self.cVR2.TelnetCommand('show ip route')
            ret1 = self.vr2.parse_VR_route_table_vlan(ret)
            hasit = self.vr2.ChkVR_a_route((lab_credentials.get('ip_0044')), ret1)
            if hasit == 1:
                break
            else:
                count += 1

        if hasit == 1:
            self.step.genInfo(('== VR2 has ' + lab_credentials.get('ip_0044') + ' in show ip route. =='))
        else:
            self.step.genInfo(('== Not Found VR2 ' + lab_credentials.get('ip_0044') + ' in show ip route. =='))
            assert_equal(hasit, '1')

        ret = self.cVR2.TelnetCommand('show ip route')
        ret1 = self.vr2.parse_VR_route_table_vlan(ret)
        total1 = ret1['Total']
        for x in range(total1):
            if ret1[x]['IP'] == (lab_credentials.get('ip_0044')):
                if ret1[x]['type'] == 'B':
                    self.step.genInfo((" == VR2 " + lab_credentials.get('ip_0044') + " is BGP route. == "))
                else:
                    self.step.genInfo((" == VR2 " + lab_credentials.get('ip_0044') + " is NOT BGP route. == "))
                    assert_equal(ret1[x]['type'], 'B')

        count = 0
        while count <= 5:
            time.sleep(10)
            ret = self.cVR2.TelnetCommand('show ip route')
            ret1 = self.vr2.parse_VR_route_table_vlan(ret)
            hasit = self.vr2.ChkVR_a_route((lab_credentials.get('ip_0045')), ret1)
            if hasit == 1:
                break
            else:
                count += 1

        if hasit == 1:
            self.step.genInfo(('== VR2 has ' + lab_credentials.get('ip_0045') + ' in show ip route. =='))
        else:
            self.step.genInfo(('== Not Found VR2 ' + lab_credentials.get('ip_0045') + ' in show ip route. =='))
            assert_equal(hasit, '1')

        ret = self.cVR2.TelnetCommand('show ip route')
        ret1 = self.vr2.parse_VR_route_table_vlan(ret)
        total1 = ret1['Total']
        for x in range(total1):
            if ret1[x]['IP'] == (lab_credentials.get('ip_0045')):
                if ret1[x]['type'] == 'B':
                    self.step.genInfo((" == VR2 " + lab_credentials.get('ip_0045') + " is BGP route. == "))
                else:
                    self.step.genInfo((" == VR2 " + lab_credentials.get('ip_0045') + " is NOT BGP route. == "))
                    assert_equal(ret1[x]['type'], 'B')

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
        ret = self.cVR1.TelnetList(['config t', 'no router ospf 1', 'no interface gig 1.10', 'exit'])
        ret = self.cVR1.TelnetList(
            ['config t', 'inter gig 1', ('ip address %s 255.255.255.0') % self.vra1_g1, 'exit', 'exit'])
        ret = self.cVR2.TelnetList(['config t', 'no router bgp 100', 'no interface gig 1.20', 'exit'])
        ret = self.cVR2.TelnetList(
            ['config t', 'inter gig 1', ('ip address %s 255.255.255.0') % self.vra2_g1, 'exit', 'exit'])
        # ret=self.cVR3.TelnetList(['config t', 'no router ospf 1', 'no interface gig 1.50', 'exit'])
        # ret=self.cVR3.TelnetList(['config t', 'inter gig 1', 'ip address %s 255.255.255.0' % self.vra5_g2, 'exit', 'exit'])
        self.ospfc = ['system auto-subnet ospf-redistribute disable', 'system auto-subnet bgp-redistribute disable']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no ospf redistribute bgp', 'no bgp neighbor %s' % self.vra2_g1, 'no bgp asn 100',
                      'no bgp redistribute ospf', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no ospf redistribute subnet-shared', 'no ospf interface lan0']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no ospf interface lan0.10', 'no system router rtr1',
                      'system router rtr1 create interface lan0 lan',
                      'system router rtr1 ip %s /24 nexthop %s vlan 0' % (self.sp1_lan0, self.vra1_g1)]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no ospf interface lan1.20', 'no system router rtr2',
                      'system router rtr2 create interface lan1 lan',
                      'system router rtr2 ip %s /24 nexthop %s vlan 0' % (self.sp1_lan1, self.vra2_g1)]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no ospf interface wan0.30', 'no system router rtr3',
                      'system router rtr3 create interface wan0 wan',
                      'system router rtr3 ip %s /24 nexthop %s vlan 0' % (self.sp1_wan0, self.vra5_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)
        # self.spsessions[0]=self.__rebootSP(self.spsessions[0])
        self.cVR1.TelnetClose()
        self.cVR2.TelnetClose()
        self.cVR3.TelnetClose()
        self.spsessions[0].close()
