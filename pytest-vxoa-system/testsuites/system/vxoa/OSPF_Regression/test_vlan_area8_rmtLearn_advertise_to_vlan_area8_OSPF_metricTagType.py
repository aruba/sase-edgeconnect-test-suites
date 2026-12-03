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
from testsuites.system.common.system_mega_tun_helpers import *
import pdb
import re
import pprint
import time


pytestmark = [
    pytest.mark.Vlan_area8_ospfBGP_rmtLearn_Advertiseto_vlanArea8_OSPF_mtagtype_RegTB,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.vlanp
]
class TestVlan_Area8_ospfBGP_rmtLearn_advertise_to_vlan_Area8_OSPF_metricTagType_RegTB(TestCase):
    """
    VXOA-45736: Verify SP1 and SP2 are in same area8 and SP1 redistribute bgp to ospf and ospf to bgp, SP2 can learn ospf from SP1 and advertise them to its vrs. 
    author: cchao
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.step.genInfo(" TestCase: vlan_area8_rmtLearn_advertise_to_vlan_area80_OSPF_metricTagType.py ")
        self.step.genInfo(
            " SP1 lan0 has ospf configed area8, SP1 lan1 has BGP configed. Check ospf is established and bgp is established. ")
        self.step.genInfo(" SP1 learn bgp route from vr2, learns ospf route from vr1, redistribute to remote SP. ")
        self.step.genInfo(
            " Remote SP redistribute subnet to its ospf peer cisco router area8 with configed metric, tag, type values. ")
        self.step.genInfo(" The remote SP has vlan 8 with its ospf peer too.")
        # ECV
        self.sp_name = ['ECVA', 'ECVB']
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
        IpAddr3 = vrs[2]['mgmt_addr']
        UserName3 = vrs[2]['login']
        PassWord3 = vrs[2]['password']
        Port3 = 23
        self.step.genInfo(" The VR3 telnet ip: %s " % IpAddr3)
        self.cVR3 = TelnetTools(IpAddr3, UserName3, PassWord3, Port3)
        self.vr3 = OSPF_VR_lib()
        self.vrnum3 = self.vr3.getVRNum(vrs[2]['name'])
        self.cVR3.TelnetOpen()
        self.cVR3.TelnetCommand('terminal length 0')
        self.vr3RouterId = '100.1.1.' + self.vrnum3
        self.vxoa_version = getApplianceVersion(self.spsessions[0], "full")
        self.version821 = self.vxoa_version.startswith('8.2.1')
        self.beyond821 = compareApplianceVersion(self.spsessions[0], "8.2.1")

    def test_Area8_ospfBGP_rmtLearn_Advertiseto_vlan_ARea8_ospf_metricTagType_RegTestB(self):
        self.step.genStep(" Building tunnel between SP1 and SP2.")
        tunnelCliCommand(self.spsessions[0], 'test1', self.sp1_wan0, self.sp2_wan0)
        tunnelCliCommand(self.spsessions[1], 'test2', self.sp2_wan0, self.sp1_wan0)
        flag = self.sp1.LoopChkTunnelOper('test1')
        if flag == "Up":
            self.step.genInfo("Tunnel from SP1 to SP2 is UP.")
        else:
            tunnelCliCommand(self.spsessions[0], 'test1', self.sp1_wan0, self.sp2_wan0)
            flag = self.sp1.LoopChkTunnelOper('test1')
            if (flag == "Up"):
                self.step.genInfo("Tunnel from SP1 to SP2 is UP.")
            else:
                self.step.genInfo("Tunnel from SP1 to SP2 is DOWN.")
                assert_equal(flag, 'Up')
        flag = self.sp2.LoopChkTunnelOper('test2')
        if flag == "Up":
            self.step.genInfo("Tunnel from SP2 to SP1 is UP.")
        else:
            tunnelCliCommand(self.spsessions[1], 'test2', self.sp2_wan0, self.sp1_wan0)
            flag = self.sp2.LoopChkTunnelOper('test2')
            if (flag == "Up"):
                self.step.genInfo("Tunnel from SP2 to SP1 is UP.")
            else:
                self.step.genInfo("Tunnel from SP2 to SP1 is DOWN.")
                assert_equal(flag, 'Up')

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
                ('network %s 0.0.0.255 area ' + lab_credentials.get('ip_0269')) % self.lan0_zero, 'exit', 'exit']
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
                      ('ospf interface lan0.10 area ' + lab_credentials.get('ip_0269'))]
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
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.vra2_g1,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.vra2_g1,
                          'bgp enable']
        else:
            self.ospfc = ['bgp disable', 'bgp asn 200', 'bgp neighbor %s remote-as 100 branch' % self.vra2_g1, 'bgp enable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Check SP1 lan1.20 BGP established with VR2. ")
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

        self.step.genStep((" Config VR2 " + lab_credentials.get('ip_0145') + " and " + lab_credentials.get('ip_0146') + " static route to redistribute to bgp, SP1 will learn them."))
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
        self.step.genStep((" Check " + lab_credentials.get('ip_0146') + " is in SP1. "))
        flag = self.sp1.SPRoute((lab_credentials.get('ip_0146') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0146') + "/32 in SP1 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0146') + "/32 in SP1 show subnet. == "))
            assert_equal(flag, '1')

        self.step.genStep((" VR1 Config " + lab_credentials.get('ip_0044') + " tag 1231 route and " + lab_credentials.get('ip_0045') + " no tag route in VR1 "))
        vrc1 = ['config t', ('ip route ' + lab_credentials.get('ip_0044') + ' 255.255.255.255 %s tag 1231') % self.tga1_eth1,
                ('ip route ' + lab_credentials.get('ip_0045') + ' 255.255.255.255 %s') % self.tga1_eth1, 'router ospf 1', 'redistribute static', 'exit',
                'exit']
        for x in vrc1:
            ret = self.cVR1.TelnetCommand(x)
            print(ret)

        self.step.genStep(" SP1 redistribute ospf and bgp routes to remote SP peer. ")
        self.step.genStep("Config SP1 redistribute ospf and bgp route to remote SP peer. ")
        if self.beyond821:
            self.sp1.createRoutemapSub(self.sps[0], self.drive_data["rtmapname"][0], map_type="subshare-out",
                                       action="permit")
            self.sp2.createRoutemapSub(self.sps[1], self.drive_data["rtmapname"][0], map_type="subshare-out",
                                       action="permit")
            self.spsessions[0].execute('system auto-subnet route-map %s outbound' % self.drive_data["rtmapname"][0])
            self.spsessions[1].execute('system auto-subnet route-map %s outbound' % self.drive_data["rtmapname"][0])
        else:
            self.ospfc = ['system auto-subnet bgp-redistribute enable', 'system auto-subnet ospf-redistribute enable']
            self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genInfo((" Check SP1 has " + lab_credentials.get('ip_0044') + " and " + lab_credentials.get('ip_0145') + " in show subnet"))
        flag = self.sp1.SPRoute((lab_credentials.get('ip_0044') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0044') + " in SP1 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0044') + " in SP1 show subnet. == "))
            assert_equal(flag, '1')

        self.step.genStep(("Verify SP2 subnet table has " + lab_credentials.get('ip_0044') + "/32 through tunnel. "))
        flag = self.sp2.SPRoute((lab_credentials.get('ip_0044') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0044') + " in SP2 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0044') + " in SP2 show subnet. == "))
            assert_equal(flag, '1')

        flag = self.sp1.SPRoute((lab_credentials.get('ip_0145') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0145') + " in SP1 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0145') + " in SP1 show subnet. == "))
            assert_equal(flag, '1')
        self.step.genStep(("Verify SP2 subnet table has " + lab_credentials.get('ip_0145') + "/32 through tunnel. "))
        flag = self.sp2.SPRoute((lab_credentials.get('ip_0145') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0145') + " in SP2 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0145') + " in SP2 show subnet. == "))
            assert_equal(flag, '1')

        self.step.genInfo(" Config VR3 vlan 50 . ")
        vrc1 = ['config t', 'interface gig 1', ('no ip address %s 255.255.255.0') % self.vra3_g1, 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR3.TelnetCommand(x)
            print(ret)
        vrc1 = ['config t', 'int gig 1.50', 'encapsulation dot1Q 50', ('ip address %s 255.255.255.0') % self.vra3_g1,
                'exit', 'exit']
        for x in vrc1:
            ret = self.cVR3.TelnetCommand(x)
            print(ret)

        self.step.genInfo(" Config VR3 ospf .")
        vrc1 = ['config t', 'router ospf 1', ('network %s 0.0.0.255 area ' + lab_credentials.get('ip_0269')) % self.sp2lan0_zero,
                'router-id %s' % self.vr3RouterId, 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR3.TelnetCommand(x)
            print(ret)

        self.step.genInfo(" Config SP2 lan0 vlan50 . ")
        self.ospfc = ['no system router rtr1', 'system router rtr1 create interface lan0 lan',
                      'system router rtr1 ip %s /24 nexthop %s vlan 50' % (self.sp2_lan0, self.vra3_g1)]
        self.sp2.config_SP_OSPF(self.ospfc)

        self.step.genInfo(" Config SP2 ospf on lan0 .")
        self.ospfc = ['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sp2routerid, 'ospf enable',
                      'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared',
                      ('ospf interface lan0.50 area ' + lab_credentials.get('ip_0269'))]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.step.genStep("Verify SP2, VR3 ospf is established ")
        self.isup = self.sp2.ChkOSPFNeighbor_State_Loop(self.vr3RouterId)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr3RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr3RouterId)

            sp = self.__rebootSP(self.spsessions[1])
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
            self.sp1 = OSPF_SP_lib(self.spsessions[0], self.sps)
            self.sp2 = OSPF_SP_lib(self.spsessions[1], self.sps)

            out2 = self.spsessions[1].execute('show version')
            self.step.genInfo(out2)
            self.sp2 = OSPF_SP_lib(self.spsessions[1], self.sps)
            self.isup = self.sp2.ChkOSPFNeighbor_State_Loop(self.vr3RouterId)
            if self.isup == 'yes':
                self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr3RouterId)
            else:
                self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr3RouterId)
                assert_equal(self.isup, 'yes')

        self.step.genInfo(" SP2, config redistribute subnet . ")
        self.step.genStep("Verify SP2, advertise out subnet share to ospf .")
        if self.beyond821:
            self.sp2.createRoutemapOSPF(self.sps[1], self.drive_data["rtmapname"][1], map_type="ospf-out",
                                        src_proto="subshare", ospf_tag="9080", metric="89", ospf_rtype="1",
                                        action="permit")
            self.spsessions[1].execute('ospf redistribute route-map %s outbound' % self.drive_data["rtmapname"][1])
        else:
            self.ospfc = ['ospf redistribute subnet-shared', 'ospf redistribute route-type shared 1',
                          'ospf redistribute route-tag shared 9080', 'ospf redistribute metric shared 89']
            self.sp2.config_SP_OSPF(self.ospfc)

        self.step.genStep(("Verify VR3, has ospf route " + lab_credentials.get('ip_0044') + "/32 ."))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR3.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr3.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0044') + '/32'):
                    self.step.genInfo((' == VR3 has route ' + lab_credentials.get('ip_0044') + '/32 . == '))
                    flag1 = 1
            if flag1 == 1:
                break
            else:
                count += 1
        if flag1 == 0:
            self.step.genInfo((' == VR3 has NO route ' + lab_credentials.get('ip_0044') + '/32 . =='))
            assert_equal(flag1, '1')

        self.step.genStep(("Verify VR3, has ospf route " + lab_credentials.get('ip_0045') + "/32 ."))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR3.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr3.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0045') + '/32'):
                    self.step.genInfo((' == VR3 has route ' + lab_credentials.get('ip_0045') + '/32 . == '))
                    flag1 = 1
            if flag1 == 1:
                break
            else:
                count += 1
        if flag1 == 0:
            self.step.genInfo((' == VR3 has NO route ' + lab_credentials.get('ip_0045') + '/32 . =='))
            assert_equal(flag1, '1')

        self.step.genStep(("Verify VR3, has ospf route " + lab_credentials.get('ip_0145') + "/32 ."))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR3.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr3.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0145') + '/32'):
                    self.step.genInfo((' == VR3 has route ' + lab_credentials.get('ip_0145') + '/32 . == '))
                    flag1 = 1
            if flag1 == 1:
                break
            else:
                count += 1
        if flag1 == 0:
            self.step.genInfo((' == VR3 has NO route ' + lab_credentials.get('ip_0145') + '/32 . =='))
            assert_equal(flag1, '1')

        self.step.genStep(("Verify VR3, has ospf route " + lab_credentials.get('ip_0146') + "/32 ."))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR3.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr3.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0146') + '/32'):
                    self.step.genInfo((' == VR3 has route ' + lab_credentials.get('ip_0146') + '/32 . == '))
                    flag1 = 1
            if flag1 == 1:
                break
            else:
                count += 1
        if flag1 == 0:
            self.step.genInfo((' == VR3 has NO route ' + lab_credentials.get('ip_0146') + '/32 . =='))
            assert_equal(flag1, '1')

        self.step.genStep(("Verify VR3, has ospf route " + lab_credentials.get('ip_0044') + "/32 with type E1."))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR3.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr3.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0044') + '/32'):
                    if type1[x]['Type'] == 'Ext1':
                        self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0044') + '/32 type E1. == '))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0044') + '/32 type is NOT E1. =='))
                        assert_equal(type1[x]['Type'], 'Ext1')
            if flag1 == 1:
                break
            else:
                count += 1

        self.step.genStep(("Verify VR3 " + lab_credentials.get('ip_0044') + "/32 has new metric number. "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR3.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr3.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0044') + '/32'):
                    if type1[x]['Cost'] == '90':
                        self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0044') + '/32 cost is 90. == '))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0044') + '/32 cost is NOT 90. == '))
                        assert_equal(type1[x]['Cost'], '90')
            if flag1 == 1:
                break
            else:
                count += 1

        self.step.genStep(
            ("Verify VR3 " + lab_credentials.get('ip_0044') + "/32 has correct new configed tag number. It should not carry old original tag number."))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR3.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr3.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0044') + '/32'):
                    if type1[x]['tag'] == '9080':
                        self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0044') + ' tag correct number 9080. =='))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0044') + ' tag is NOT 9080. =='))
                        self.step.genInfo((' VR3 route ' + lab_credentials.get('ip_0044') + ' : %s ') % type1[x]['tag'])
                        assert_equal(type1[x]['tag'], '9080')
            if flag1 == 1:
                break
            else:
                count += 1
                self.step.genInfo((" The count for finding " + lab_credentials.get('ip_0044') + " correct tag num: %s ") % count)

        self.step.genStep(("Verify VR3, has ospf route " + lab_credentials.get('ip_0145') + "/32 with type E1."))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR3.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr3.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0145') + '/32'):
                    if type1[x]['Type'] == 'Ext1':
                        self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0145') + '/32 type E1. == '))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0145') + '/32 type is NOT E1. =='))
                        assert_equal(type1[x]['Type'], 'Ext1')
            if flag1 == 1:
                break
            else:
                count += 1

        self.step.genStep(("Verify VR3 " + lab_credentials.get('ip_0145') + "/32 has new metric number. "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR3.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr3.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0145') + '/32'):
                    if type1[x]['Cost'] == '90':
                        self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0145') + '/32 cost is 90. == '))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0145') + '/32 cost is NOT 90. == '))
                        assert_equal(type1[x]['Cost'], '90')
            if flag1 == 1:
                break
            else:
                count += 1

        self.step.genStep(("Verify VR3 " + lab_credentials.get('ip_0145') + "/32 has correct tag number. "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR3.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr3.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0145') + '/32'):
                    if type1[x]['tag'] == '9080':
                        self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0145') + ' tag correct number 8889. =='))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0145') + ' tag is NOT 9080. =='))
                        self.step.genInfo((' VR3 route ' + lab_credentials.get('ip_0145') + ' : %s ') % type1[x]['tag'])
                        assert_equal(type1[x]['tag'], '9080')
            if flag1 == 1:
                break
            else:
                count += 1
                self.step.genInfo((" The count for finding " + lab_credentials.get('ip_0145') + " correct tag num: %s ") % count)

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
        ret = self.cVR1.TelnetList(['config t', 'no router ospf 1', 'no interface gig 1.10', 'exit'])
        ret = self.cVR1.TelnetList(
            ['config t', 'inter gig 1', ('ip address %s 255.255.255.0') % self.vra1_g1, 'exit', 'exit'])
        ret = self.cVR2.TelnetList(['config t', 'no router bgp 100', 'no interface gig 1.20', 'exit'])
        ret = self.cVR2.TelnetList(
            ['config t', 'inter gig 1', ('ip address %s 255.255.255.0') % self.vra2_g1, 'exit', 'exit'])
        ret = self.cVR3.TelnetList(['config t', 'no router ospf 1', 'no interface gig 1.50', 'exit'])
        ret = self.cVR3.TelnetList(
            ['config t', 'inter gig 1', ('ip address %s 255.255.255.0') % self.vra3_g1, 'exit', 'exit'])
        self.ospfc = ['system auto-subnet ospf-redistribute disable', 'system auto-subnet bgp-redistribute disable',
                      'no ospf interface lan0']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no bgp neighbor %s' % self.vra2_g1, 'no bgp asn 100', 'no bgp redistribute ospf', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no ospf redistribute subnet-shared', 'no ospf redistribute bgp',
                      'ospf redistribute route-tag bgp 0', 'no ospf interface lan0.10']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no ospf interface lan0.10', 'no system router rtr1',
                      'system router rtr1 create interface lan0 lan',
                      'system router rtr1 ip %s /24 nexthop %s vlan 0' % (self.sp1_lan0, self.vra1_g1)]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no ospf interface lan1.20', 'no system router rtr2',
                      'system router rtr2 create interface lan1 lan',
                      'system router rtr2 ip %s /24 nexthop %s vlan 0' % (self.sp1_lan1, self.vra2_g1)]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfcc = ['ospf redistribute route-type shared 2', 'ospf redistribute route-tag shared 0',
                       'ospf redistribute metric shared 0', 'no ospf redistribute subnet-shared']
        self.sp2.config_SP_OSPF(self.ospfcc)
        self.ospfc = ['no ospf interface lan0.50', 'no system router rtr1',
                      'system router rtr1 create interface lan0 lan',
                      'system router rtr1 ip %s /24 nexthop %s vlan 0' % (self.sp2_lan0, self.vra3_g1)]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.cVR1.TelnetClose()
        self.cVR2.TelnetClose()
        self.cVR3.TelnetClose()
        self.spsessions[0].close()
        self.spsessions[1].close()
