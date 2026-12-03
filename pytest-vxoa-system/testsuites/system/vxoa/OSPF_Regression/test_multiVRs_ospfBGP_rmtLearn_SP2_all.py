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
    pytest.mark.multiVRs_ospfBGP_rmtLearn_SP2_all_RegTB,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.multi
]
class Test_multiVRS_ospfBGP_rmtLearn_SP2_all_RegTestBed(TestCase):
    """
    VXOA-40202: Inline Router Mode OSPF & BGP Mixed Environment: SP1 learns ospf routes from SP2 and advertises them to its ospf neighbor with correct tag number, same thing for SP2.
    author: cchao
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.step.genInfo(" TestCase: multiVRS_ospfBGP_rmtLearn.py ")
        self.step.genInfo(" VR3, VR4 are vswitch together with SP2 lan0. VR8 ospf with SP2 wan1.")
        self.step.genInfo(
            " SP1 has ospf on lan0, bgp branch on lan1. SP1 and SP2 can redistribute routes to each other.")
        self.step.genInfo(
            " SP1 advertises subnet to its cisco routers, SP2 advertises subnet to its cisco routers. Check the tag number of these routes are carried over correctly.")
        self.step.genInfo(
            " SP1 learns VR3, VR4 ospf routes and advertise out to VR1. SP2 learns VR1 ospf route, VR2 BGP route and advertise out to VR3, VR4, VR8.")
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
        self.sp2lan0, self.sp2lan0_zero = self.sp2.SPNetwork(self.tb_params['ecvb-lan0-ip'])
        self.sp2lan1, self.sp2lan1_zero = self.sp2.SPNetwork(self.tb_params['ecvb-lan1-ip'])
        self.sp2wan0, self.sp2wan0_zero = self.sp2.SPNetwork(self.tb_params['ecvb-wan0-ip'])
        self.sp2wan1, self.sp2wan1_zero = self.sp2.SPNetwork(self.tb_params['ecvb-wan1-ip'])
        self.sp2routerid = self.sp2lan0 + '.100'

        self.sp2_lan0 = self.tb_params['ecvb-lan0-ip']
        print("self.sp2_lan0 = %s " % self.sp2_lan0)
        self.sp2_lan1 = self.tb_params['ecvb-lan1-ip']
        print("self.sp2_lan1 = %s " % self.sp2_lan1)
        self.sp2_wan0 = self.tb_params['ecvb-wan0-ip']
        print("self.sp2_wan0 = %s " % self.sp2_wan0)
        self.sp2_wan1 = self.tb_params['ecvb-wan1-ip']
        print("self.sp2_wan1 = %s " % self.sp2_wan1)

        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp1lan0, self.sp1lan0_zero = self.sp1.SPNetwork(self.tb_params['ecva-lan0-ip'])
        self.sp1lan1, self.sp1lan1_zero = self.sp1.SPNetwork(self.tb_params['ecva-lan1-ip'])
        self.sp1wan0, self.sp1wan0_zero = self.sp1.SPNetwork(self.tb_params['ecva-wan0-ip'])
        self.sp1wan1, self.sp1wan1_zero = self.sp1.SPNetwork(self.tb_params['ecva-wan1-ip'])
        self.sp1routerid = self.sp1lan0 + '.100'

        self.sp1_lan0 = self.tb_params['ecva-lan0-ip']
        print("self.sp1_lan0 = %s " % self.sp1_lan0)
        self.sp1_lan1 = self.tb_params['ecva-lan1-ip']
        print("self.sp1_lan1 = %s " % self.sp1_lan1)
        self.sp1_wan0 = self.tb_params['ecva-wan0-ip']
        print("self.sp1_wan0 = %s " % self.sp1_wan0)
        self.sp1_wan1 = self.tb_params['ecva-wan1-ip']
        print("self.sp1_wan1 = %s " % self.sp1_wan1)

        self.vr1_g1 = self.tb_params['VR1-g1']
        print("vr1_g1 = %s " % self.vr1_g1)
        self.vr1_g2 = self.tb_params['VR1-g2']
        print("vr1_g2 = %s " % self.vr1_g2)

        self.vr2_g1 = self.tb_params['VR2-g1']
        print("vr2_g1 = %s " % self.vr2_g1)
        self.vr2_g2 = self.tb_params['VR2-g2']
        print("vr2_g2 = %s " % self.vr2_g2)

        self.vr3_g1 = self.tb_params['VR3-g1']
        print("vr3_g1 = %s " % self.vr3_g1)
        self.vr3_g2 = self.tb_params['VR3-g2']
        print("vr3_g2 = %s " % self.vr3_g2)
        self.vr3_g3 = self.tb_params['VR3-g3']
        print("vr3_g3 = %s " % self.vr3_g3)

        self.vr4_g1 = self.tb_params['VR4-g1']
        print("vr4_g1 = %s " % self.vr4_g1)
        self.vr4_g2 = self.tb_params['VR4-g2']
        print("vr4_g2 = %s " % self.vr4_g2)
        self.vr4_g3 = self.tb_params['VR4-g3']
        print("vr4_g3 = %s " % self.vr4_g3)

        self.vr8_g1 = self.tb_params['VR8-g1']
        print("vr8_g1 = %s " % self.vr8_g1)
        self.vr8_g2 = self.tb_params['VR8-g2']
        print("vr8_g2 = %s " % self.vr8_g2)

        self.tga1_eth1 = self.tb_params['ospfreg-tga1']
        print("self.tga1_eth1 = %s " % self.tga1_eth1)
        self.tga2_eth1 = self.tb_params['ospfreg-tga2']
        print("self.tga2_eth1 = %s " % self.tga2_eth1)

        self.tgb1_eth1 = self.tb_params['ospfreg-tgb1']
        print("self.tgb1_eth1 = %s " % self.tgb1_eth1)
        self.tgb2_eth1 = self.tb_params['ospfreg-tgb2']
        print("self.tgb2_eth1 = %s " % self.tgb2_eth1)

        self.wanem2_eth2 = self.tb_params['wanem2-eth2']
        self.step.genInfo("self.wanem2_eth2 : %s" % self.wanem2_eth2)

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
        self.cVR2 = TelnetTools(IpAddr2, UserName2, PassWord2, Port2)
        self.vr2 = OSPF_VR_lib()
        self.vrnum2 = self.vr2.getVRNum(vrs[1]['name'])
        self.cVR2.TelnetOpen()
        self.cVR2.TelnetCommand('terminal length 0')
        self.vr2RouterId = '100.1.1.' + self.vrnum2

        # VR3
        testbed = unittest_globals.UnitTestGlobals.getTestbed()
        vrs = testbed.VRs()
        print("   %%%   ")
        pp = pprint.PrettyPrinter(indent=4)
        pp.pprint(vrs)
        print("   %%%   ")
        IpAddr3 = vrs[2]['mgmt_addr']
        self.step.genInfo(" The VR3 telnet ip: %s " % IpAddr3)
        UserName3 = vrs[2]['login']
        PassWord3 = vrs[2]['password']
        Port3 = 23
        self.cVR3 = TelnetTools(IpAddr3, UserName3, PassWord3, Port3)
        self.vr3 = OSPF_VR_lib()
        self.vrnum3 = self.vr3.getVRNum(vrs[2]['name'])
        self.cVR3.TelnetOpen()
        self.cVR3.TelnetCommand('terminal length 0')
        self.vr3RouterId = '100.1.1.' + self.vrnum3
        print(" self.vr3RouterId : %s" % self.vr3RouterId)

        # VR4        
        testbed = unittest_globals.UnitTestGlobals.getTestbed()
        vrs = testbed.VRs()
        print("   %%%   ")
        pp = pprint.PrettyPrinter(indent=4)
        pp.pprint(vrs)
        print("   %%%   ")
        IpAddr4 = vrs[3]['mgmt_addr']
        self.step.genInfo(" The VR4 telnet ip: %s " % IpAddr4)
        UserName4 = vrs[3]['login']
        PassWord4 = vrs[3]['password']
        Port4 = 23
        self.cVR4 = TelnetTools(IpAddr4, UserName4, PassWord4, Port4)
        self.vr4 = OSPF_VR_lib()
        self.vrnum4 = self.vr4.getVRNum(vrs[3]['name'])
        self.cVR4.TelnetOpen()
        self.cVR4.TelnetCommand('terminal length 0')
        self.vr4RouterId = '100.1.1.' + self.vrnum4
        print(" self.vr4RouterId : %s" % self.vr4RouterId)

        # VR8
        count = len(vrs)
        for x in range(int(count)):
            if vrs[x]['name'] == 'VR8':
                self.IpAddr8 = vrs[x]['mgmt_addr']
                self.UserName8 = vrs[x]['login']
                self.PassWord8 = vrs[x]['password']
        self.Port8 = 23
        self.step.genInfo(" The VR8 telnet ip : %s" % self.IpAddr8)
        self.cVR8 = TelnetTools(self.IpAddr8, self.UserName8, self.PassWord8, self.Port8)
        self.vr8 = OSPF_VR_lib()
        self.vrc8num = self.vr8.getVRNum(vrs[x]['name'])
        self.cVR8.TelnetOpen()
        self.cVR8.TelnetCommand('terminal length 0')
        self.vr8RouterId = '100.1.1.' + self.vrc8num
        print(" self.vr8RouterId : %s" % self.vr8RouterId)

        self.vxoa_version = getApplianceVersion(self.spsessions[0], "full")
        self.version821 = self.vxoa_version.startswith('8.2.1')
        self.beyond821 = compareApplianceVersion(self.spsessions[0], "8.2.1")

    def test_multiVRs_ospfBGP_rmtLearn_SP2_all_RegTB(self):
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

        self.step.genStep(" Config VR3 ospf. ")
        vrc1 = ['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum3,
                ('network %s 0.0.0.255 area 0') % self.sp2lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR3.TelnetCommand(x)
            print(ret)
        self.step.genStep(" Config VR4 ospf. ")
        vrc1 = ['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum4,
                ('network %s 0.0.0.255 area 0') % self.sp2lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR4.TelnetCommand(x)
            print(ret)
        time.sleep(15)
        self.step.genStep("Config SP2 ospf on lan0. ")
        self.ospfc = ['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sp2routerid, 'ospf enable',
                      'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared',
                      ('ospf interface lan0 area 0.0.0.0')]
        self.sp2.config_SP_OSPF(self.ospfc)

        if self.beyond821:
            self.step.genStep(" Config SP redistribute ospf,bgp routes to peer.")
            self.sp1.createRoutemapSub(self.sps[0], self.drive_data["rtmapname"][0], map_type="subshare-out",
                                       action="permit")
            self.sp2.createRoutemapSub(self.sps[1], self.drive_data["rtmapname"][0], map_type="subshare-out",
                                       action="permit")
            self.spsessions[0].execute('system auto-subnet route-map %s outbound' % self.drive_data["rtmapname"][0])
            self.spsessions[1].execute('system auto-subnet route-map %s outbound' % self.drive_data["rtmapname"][0])
        else:
            self.step.genStep("Config SP2 redistribute ospf, bgp to subnet share. ")
            self.ospfc = ['system auto-subnet ospf-redistribute enable', 'system auto-subnet bgp-redistribute enable']
            self.sp2.config_SP_OSPF(self.ospfc)

            self.step.genStep("Config SP1 redistribute ospf, bgp to subnet share. ")
            self.ospfc = ['system auto-subnet ospf-redistribute enable', 'system auto-subnet bgp-redistribute enable']
            self.sp1.config_SP_OSPF(self.ospfc)

        time.sleep(15)
        self.step.genStep("Verify SP2, VR3 ospf is established ")
        self.isup = self.sp2.ChkOSPFNeighbor_State_Loop(self.vr3RouterId)
        if self.isup == 'yes':
            self.step.genInfo("OSPF neighbor %s, State is Up and Admin is Up" % self.vr3RouterId)
        else:
            self.step.genInfo("OSPF neighbor %s, State is NOT up" % self.vr3RouterId)
            assert_equal(self.isup, 'yes')

        self.step.genStep("Verify SP2, VR4 ospf is established ")
        self.isup = self.sp2.ChkOSPFNeighbor_State_Loop(self.vr4RouterId)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr4RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr4RouterId)
            assert_equal(self.isup, 'yes')

        self.step.genStep(" Config static route in VR3.")
        vrc1 = ['config t', ('ip route ' + lab_credentials.get('ip_0133') + ' 255.255.255.255 %s tag 3111') % self.tgb1_eth1, 'exit']
        for x in vrc1:
            ret = self.cVR3.TelnetCommand(x)
            print(ret)

        self.step.genInfo(" Config static route in VR4.")
        vrc1 = ['config t', ('ip route ' + lab_credentials.get('ip_0137') + ' 255.255.255.255 %s') % self.tgb2_eth1, 'exit']
        for x in vrc1:
            ret = self.cVR4.TelnetCommand(x)
            print(ret)

        self.step.genStep(" Redistribute static route in VR3.")
        vrc1 = ['config t', 'router ospf 1', 'redistribute static', 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR3.TelnetCommand(x)
            print(ret)

        self.step.genStep(" Ridstribute static route in VR4.")
        vrc1 = ['config t', 'router ospf 1', 'redistribute static', 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR4.TelnetCommand(x)
            print(ret)

        self.step.genStep(" Config VR8 ospf. ")
        vrc1 = ['config t', 'router ospf 1', 'router-id %s' % self.vr8RouterId,
                ('network %s 0.0.0.255 area 0') % self.sp2wan1_zero, 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR8.TelnetCommand(x)
            print(ret)

        self.step.genStep(" Config ospf SP2 wan1. ")
        self.ospfc = [('ospf interface wan1 area 0.0.0.0')]
        self.sp2.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Verify SP2 and VR8 ospf established. ")
        self.isup = self.sp2.ChkOSPFNeighbor_State_Loop(self.vr8RouterId)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr8RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr8RouterId)
            assert_equal(self.isup, 'yes')

        self.step.genStep((" Check SP2 has " + lab_credentials.get('ip_0133') + " and " + lab_credentials.get('ip_0137')))
        flag = self.sp2.SPRoute((lab_credentials.get('ip_0133') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0133') + "/32 in SP2 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0133') + "/32 in SP2 show subnet. == "))
            assert_equal(flag, '1')

        self.step.genStep((" Check SP2 has " + lab_credentials.get('ip_0133') + " and " + lab_credentials.get('ip_0137')))
        flag = self.sp2.SPRoute((lab_credentials.get('ip_0137') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0137') + "/32 in SP2 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0137') + "/32 in SP2 show subnet. == "))
            assert_equal(flag, '1')

        # Check SP2 <redacted-ip> tag number 3111
        self.step.genStep(("Verify SP2 subnet table has " + lab_credentials.get('ip_0133') + "/32 with correct tag number."))
        tagnum = self.sp2.ChkTag((lab_credentials.get('ip_0133') + '/32'))
        if tagnum == '3111':
            self.step.genInfo(('== ' + lab_credentials.get('ip_0133') + '/32 has correct tag number : %s in SP2 subnet table ==') % tagnum)
        else:
            self.step.genInfo(('== ' + lab_credentials.get('ip_0133') + '/32 has wrong tag number : %s in SP2 subnet table ==') % tagnum)
            assert_equal(tagnum, '3111')

        self.step.genStep(("Verify SP2 subnet table has " + lab_credentials.get('ip_0133') + "/32 with source is OSPF. "))
        flag = self.sp1.SPRoute((lab_credentials.get('ip_0133') + '/32'))

        count = 0
        while count <= 10:
            time.sleep(10)
            print(" COUNT : %s" % count)
            self.subd = self.sp2.getSubnetTable()
            num = self.subd['RouteTotalNumber']
            print(num)
            for y in range(int(num)):
                if self.subd[y]['IP'] == (lab_credentials.get('ip_0133') + '/32'):
                    self.step.genInfo(('== Found ' + lab_credentials.get('ip_0133') + '/32 in SP2 subnet table =='))
                    flag1 = 1
                    bb1 = self.subd[y]['Details_A'].split(',')
                    print(bb1)
                    if bb1[0] == 'LRN_OSPF':
                        self.step.genInfo(('== ' + lab_credentials.get('ip_0133') + '/32 source is OSPF in SP2 subnet table =='))
                        flag2 = 1
                        break
            if flag1 == 1 and flag2 == 1:
                break
            count += 1
        if flag1 == 0:
            self.step.genInfo(('== NOT Found ' + lab_credentials.get('ip_0133') + '/32 in SP2 subnet table =='))
            assert_equal(flag1, 1)
        if flag2 == 0:
            self.step.genInfo(('== ' + lab_credentials.get('ip_0133') + '/32 has WRONG source in SP2 subnet table =='))
            assert_equal(flag2, 1)

        ##########################################
        # Config SP1 ospf with VR1, BGP with VR2
        self.step.genStep("Config VR1 ospf area 0")
        vrc1 = ['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum1,
                ('network %s 0.0.0.255 area 0') % self.sp1lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR1.TelnetCommand(x)
            print(ret)

        self.step.genStep("Config VR2 BGP")
        vrc3 = ['config t', 'no router ospf 1', 'router bgp 100', 'neighbor %s remote-as 200' % self.sp1_lan1,
                'neighbor %s soft-reconfiguration inbound' % self.sp1_lan1, 'exit', 'exit']
        for x in vrc3:
            ret = self.cVR2.TelnetCommand(x)
            print(ret)

        self.step.genStep("Config SP1 ospf area 0 on lan0, BGP on wan0")
        self.ospfc = ['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sp1routerid, 'ospf enable',
                      'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared',
                      ('ospf interface lan0 area 0.0.0.0')]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ninfo = self.sp1.getOSPFNeighbor_Info()
        self.step.genStep("Verify SP1, VR1 ospf is established ")
        self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr1RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr1RouterId)
            assert_equal(self.isup, 'yes')

        # Verify SP1, VR2 BGP is established
        self.step.genStep("Verify SP1, VR2 BGP is established ")
        if self.beyond821:
            self.ospfc = ['bgp disable', 'bgp asn 200', 'bgp neighbor %s remote-as 100' % self.vr2_g1,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.vr2_g1,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.vr2_g1,
                          'bgp enable']
        else:
            self.ospfc = ['bgp disable', 'bgp asn 200', 'bgp neighbor %s remote-as 100 branch-transit' % self.vr2_g1,
                          'bgp enable']
        self.sp1.config_SP_OSPF(self.ospfc)
        bgpup = self.sp1.ChkBGPState(self.vr2_g1)
        if bgpup == 1:
            self.step.genInfo('== SP1 bgp with VR2 is up. ==')
        else:
            self.step.genInfo('== SP1 bgp with VR2 is NOT up. ==')
            self.spsessions[0] = self.__rebootSP(self.spsessions[0])
            out2 = self.spsessions[0].execute('show version')
            self.step.genInfo(out2)
            self.sp1 = OSPF_SP_lib(self.spsessions[0], self.sps)
            bgpup = self.sp1.ChkBGPState(self.vr2_g1)
            if bgpup == 1:
                self.step.genInfo(' == SP1 bgp with VR2 is UP.')
            else:
                self.step.genInfo('== SP1 bgp with VR2 is NOT up. ==')
                assert_equal(bgpup, '1')

        self.step.genStep((" VR1 Config " + lab_credentials.get('ip_0044') + " tag 1231 route and " + lab_credentials.get('ip_0045') + " no tag route in VR1 "))
        vrc1 = ['config t', ('ip route ' + lab_credentials.get('ip_0044') + ' 255.255.255.255 %s tag 1231') % self.tga1_eth1,
                ('ip route ' + lab_credentials.get('ip_0045') + ' 255.255.255.255 %s') % self.tga1_eth1, 'router ospf 1', 'redistribute static', 'exit',
                'exit']
        for x in vrc1:
            ret = self.cVR1.TelnetCommand(x)
            print(ret)

        self.step.genStep((" Configed " + lab_credentials.get('ip_0145') + "/32 static route and redistribute to BGP in VR2. "))
        vrc2 = ['config t', ('ip route ' + lab_credentials.get('ip_0145') + ' 255.255.255.255 %s tag 4111') % self.tga2_eth1,
                ('ip route ' + lab_credentials.get('ip_0146') + ' 255.255.255.255 %s') % self.tga2_eth1, 'exit']
        for x in vrc2:
            ret = self.cVR2.TelnetCommand(x)
            print(ret)
        vrc3 = ['config t', 'router bgp 100', 'redistribute static', 'exit', 'exit']
        for x in vrc3:
            ret = self.cVR2.TelnetCommand(x)
            print(ret)

        # SP1 should have <redacted-ip>, <redacted-ip> and SP2 should have <redacted-ip> and <redacted-ip> and <redacted-ip>
        self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0133') + " and " + lab_credentials.get('ip_0137')))
        count = gotit = 0
        while count <= 10:
            time.sleep(10)
            flag = self.sp1.SPRoute((lab_credentials.get('ip_0133') + '/32'))
            if flag == 1:
                self.step.genInfo((" == Found " + lab_credentials.get('ip_0133') + "/32 in SP1 show subnet. == "))
                gotit = 1
                break
            else:
                self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0133') + "/32 in SP1 show subnet. == "))
                count += 1
        if gotit == 0:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0133') + "/32 in SP1 show subnet. == "))
            assert_equal(gotit, '1')

        self.step.genStep((" Check SP1 has " + lab_credentials.get('ip_0133') + " and " + lab_credentials.get('ip_0137')))
        flag = self.sp1.SPRoute((lab_credentials.get('ip_0137') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0137') + "/32 in SP1 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0137') + "/32 in SP1 show subnet. == "))
            assert_equal(flag, '1')

        self.step.genStep(("Verify SP1 subnet table has " + lab_credentials.get('ip_0133') + "/32 with correct tag number."))
        tagnum = self.sp1.ChkTag((lab_credentials.get('ip_0133') + '/32'))
        if tagnum == '3111':
            self.step.genInfo(('== ' + lab_credentials.get('ip_0133') + '/32 has correct tag number : %s in SP1 subnet table ==') % tagnum)
        else:
            self.step.genInfo(('== ' + lab_credentials.get('ip_0133') + '/32 has wrong tag number : %s in SP1 subnet table ==') % tagnum)
            assert_equal(tagnum, '3111')

        # SP2 has <redacted-ip> and <redacted-ip> and <redacted-ip>
        self.step.genStep((" Check SP2 has " + lab_credentials.get('ip_0044') + " and " + lab_credentials.get('ip_0045') + " and " + lab_credentials.get('ip_0145')))
        flag = self.sp1.SPRoute((lab_credentials.get('ip_0044') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0044') + "/32 in SP2 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0044') + "/32 in SP2 show subnet. == "))
            assert_equal(flag, '1')

        flag = self.sp1.SPRoute((lab_credentials.get('ip_0045') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0045') + "/32 in SP2 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0045') + "/32 in SP2 show subnet. == "))
            assert_equal(flag, '1')

        flag = self.sp1.SPRoute((lab_credentials.get('ip_0145') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0145') + "/32 in SP2 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0145') + "/32 in SP2 show subnet. == "))
            assert_equal(flag, '1')

        # Check SP1 <redacted-ip> tag number 3111
        self.step.genStep(("Verify SP1 subnet table has " + lab_credentials.get('ip_0133') + "/32 with correct tag number."))
        tagnum = self.sp1.ChkTag((lab_credentials.get('ip_0133') + '/32'))
        if tagnum == '3111':
            self.step.genInfo(('== ' + lab_credentials.get('ip_0133') + '/32 has correct tag number : %s in SP1 subnet table ==') % tagnum)
        else:
            self.step.genInfo(('== ' + lab_credentials.get('ip_0133') + '/32 has wrong tag number : %s in SP1 subnet table ==') % tagnum)
            assert_equal(tagnum, '3111')

        # Check SP2 <redacted-ip> tag number 1231
        self.step.genStep(("Verify SP2 subnet table has " + lab_credentials.get('ip_0044') + "/32 with correct tag number."))
        tagnum = self.sp2.ChkTag((lab_credentials.get('ip_0044') + '/32'))
        if tagnum == '1231':
            self.step.genInfo(('== ' + lab_credentials.get('ip_0044') + '/32 has correct tag number : %s in SP2 subnet table ==') % tagnum)
        else:
            self.step.genInfo(('== ' + lab_credentials.get('ip_0044') + '/32 has wrong tag number : %s in SP2 subnet table ==') % tagnum)
            assert_equal(tagnum, '1231')

        self.step.genStep(("Verify SP2 subnet table has " + lab_credentials.get('ip_0045') + "/32 with correct tag number."))
        tagnum = self.sp2.ChkTag((lab_credentials.get('ip_0045') + '/32'))
        if tagnum == '0':
            self.step.genInfo(('== ' + lab_credentials.get('ip_0045') + '/32 has correct tag number : %s in SP2 subnet table ==') % tagnum)
        else:
            self.step.genInfo(('== ' + lab_credentials.get('ip_0045') + '/32 has wrong tag number : %s in SP2 subnet table ==') % tagnum)
            assert_equal(tagnum, '0')

        self.step.genStep(("Verify SP2 subnet table has " + lab_credentials.get('ip_0145') + "/32 with correct tag number."))
        tagnum = self.sp2.ChkTag((lab_credentials.get('ip_0145') + '/32'))
        if tagnum == '0':
            self.step.genInfo(('== ' + lab_credentials.get('ip_0145') + '/32 has correct tag number : %s in SP2 subnet table ==') % tagnum)
        else:
            self.step.genInfo(('== ' + lab_credentials.get('ip_0145') + '/32 has wrong tag number : %s in SP2 subnet table ==') % tagnum)
            assert_equal(tagnum, '0')

        ###############################################
        # Config SP1 redistribute subnet share to ospf
        if self.beyond821:
            self.step.genStep(" Config SP redistribute subnet share to ospf. ")
            self.sp1.createRoutemapOSPF(self.sps[0], self.drive_data["rtmapname"][1], map_type="ospf-out",
                                        src_proto="subshare", action="permit")
            self.sp2.createRoutemapOSPF(self.sps[1], self.drive_data["rtmapname"][1], map_type="ospf-out",
                                        src_proto="subshare", action="permit")
            self.spsessions[0].execute('ospf redistribute route-map %s outbound' % self.drive_data["rtmapname"][1])
            self.spsessions[1].execute('ospf redistribute route-map %s outbound' % self.drive_data["rtmapname"][1])
        else:
            self.step.genStep(" Config SP1 redistribute subnet share to ospf. ")
            self.ospfc = ['ospf redistribute subnet-shared']
            self.sp1.config_SP_OSPF(self.ospfc)

            # Config SP1 redistribute ospf and bgp routes to subnet share.
            self.step.genStep(" Config SP1 redistribute ospf and bgp routes to subnet share.")
            self.ospfc = ['system auto-subnet ospf-redistribute enable', 'system auto-subnet bgp-redistribute enable']
            self.sp1.config_SP_OSPF(self.ospfc)

            # Config SP2 redistribute ospf routes to subnet share.
            self.step.genStep(" Config SP1 redistribute ospf and bgp routes to subnet share.")
            self.ospfc = ['system auto-subnet ospf-redistribute enable']
            self.sp2.config_SP_OSPF(self.ospfc)

            # Config SP2 redistribute subnet share to ospf
            self.ospfc = ['ospf redistribute subnet-shared']
            self.sp2.config_SP_OSPF(self.ospfc)

        ###############################################
        """
        self.cVR1.TelnetOpen()
        self.cVR1.TelnetCommand('terminal length 0')

        self.cVR2.TelnetOpen()
        self.cVR2.TelnetCommand('terminal length 0')

        self.cVR3.TelnetOpen()
        self.cVR3.TelnetCommand('terminal length 0')

        self.cVR4.TelnetOpen()
        self.cVR4.TelnetCommand('terminal length 0')

        self.cVR8.TelnetOpen()
        self.cVR8.TelnetCommand('terminal length 0')
        """
        # Check VR3, VR4, VR8 have ospf routes <redacted-ip>, <redacted-ip>, <redacted-ip>
        self.step.genInfo((" Check VR8 has " + lab_credentials.get('ip_0044') + "  "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)

            try:
                ret = self.cVR8.TelnetCommand('show ip ospf rib')
                print(ret)
            except Exception as e:
                self.step.genInfo(e)
                if "telnet connection closed" in e:
                    self.cVR8.TelnetOpen()
                    self.cVR8.TelnetCommand('terminal length 0')

            type1 = self.vr8.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0044') + '/32'):
                    self.step.genInfo(' == Found VR8 has route 1.2.3.1. == ')
                    flag1 = 1

            if flag1 == 1:
                break
            else:
                count += 1
        if flag1 == 0:
            self.step.genInfo(' == Not find VR8 route 1.2.3.1. == ')
            assert_equal(flag1, '1')

        self.step.genInfo((" Check VR8 has " + lab_credentials.get('ip_0145') + " "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR8.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr8.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0145') + '/32'):
                    self.step.genInfo(' == Found VR8 has route 4.1.1.1. == ')
                    flag1 = 1

            if flag1 == 1:
                break
            else:
                count += 1
        if flag1 == 0:
            self.step.genInfo(' == Not find VR8 route 4.1.1.1. == ')
            assert_equal(flag1, '1')

        self.step.genInfo((" Check VR8 has " + lab_credentials.get('ip_0045') + "  "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR8.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr8.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0045') + '/32'):
                    self.step.genInfo(' == Found VR8 has route 1.2.3.2. == ')
                    flag1 = 1

            if flag1 == 1:
                break
            else:
                count += 1
        if flag1 == 0:
            self.step.genInfo(' == Not find VR8 route 1.2.3.2. == ')
            assert_equal(flag1, '1')

        self.step.genInfo((" Check VR3 has " + lab_credentials.get('ip_0044') + "  "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)

            try:
                ret = self.cVR3.TelnetCommand('show ip ospf rib')
                print(ret)
            except Exception as e:
                self.step.genInfo(e)
                if "telnet connection closed" in e:
                    self.cVR3.TelnetOpen()
                    self.cVR3.TelnetCommand('terminal length 0')

            type1 = self.vr3.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0044') + '/32'):
                    self.step.genInfo(' == Found VR3 has route 1.2.3.1. == ')
                    flag1 = 1

            if flag1 == 1:
                break
            else:
                count += 1
        if flag1 == 0:
            self.step.genInfo(' == Not find VR3 route 1.2.3.1. == ')
            assert_equal(flag1, '1')

        self.step.genInfo((" Check VR3 has " + lab_credentials.get('ip_0145') + " "))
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
                    self.step.genInfo(' == Found VR3 has route 4.1.1.1. == ')
                    flag1 = 1

            if flag1 == 1:
                break
            else:
                count += 1
        if flag1 == 0:
            self.step.genInfo(' == Not find VR3 route 4.1.1.1. == ')
            assert_equal(flag1, '1')

        self.step.genInfo((" Check VR3 has " + lab_credentials.get('ip_0045') + "  "))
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
                    self.step.genInfo(' == Found VR3 has route 1.2.3.2. == ')
                    flag1 = 1

            if flag1 == 1:
                break
            else:
                count += 1
        if flag1 == 0:
            self.step.genInfo(' == Not find VR3 route 1.2.3.2. == ')
            assert_equal(flag1, '1')

        self.step.genInfo((" Check VR4 has " + lab_credentials.get('ip_0044') + "  "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)

            try:
                ret = self.cVR4.TelnetCommand('show ip ospf rib')
                print(ret)
            except Exception as e:
                self.step.genInfo(e)
                if "telnet connection closed" in e:
                    self.cVR4.TelnetOpen()
                    self.cVR4.TelnetCommand('terminal length 0')

            type1 = self.vr4.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0044') + '/32'):
                    self.step.genInfo(' == Found VR4 has route 1.2.3.1. == ')
                    flag1 = 1

            if flag1 == 1:
                break
            else:
                count += 1
        if flag1 == 0:
            self.step.genInfo(' == Not find VR4 route 1.2.3.1. == ')
            assert_equal(flag1, '1')

        self.step.genInfo((" Check VR4 has " + lab_credentials.get('ip_0145') + " "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR4.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr4.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0145') + '/32'):
                    self.step.genInfo(' == Found VR4 has route 4.1.1.1. == ')
                    flag1 = 1

            if flag1 == 1:
                break
            else:
                count += 1
        if flag1 == 0:
            self.step.genInfo(' == Not find VR4 route 4.1.1.1. == ')
            assert_equal(flag1, '1')

        self.step.genInfo((" Check VR4 has " + lab_credentials.get('ip_0045') + "  "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR4.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr4.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0045') + '/32'):
                    self.step.genInfo(' == Found VR4 has route 1.2.3.2. == ')
                    flag1 = 1

            if flag1 == 1:
                break
            else:
                count += 1
        if flag1 == 0:
            self.step.genInfo(' == Not find VR4 route 1.2.3.2. == ')
            assert_equal(flag1, '1')

        ###############################################
        # Check VR1 have ospf routes <redacted-ip> , <redacted-ip>
        self.step.genInfo((" Check VR1 has " + lab_credentials.get('ip_0133') + "  "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)

            try:
                ret = self.cVR1.TelnetCommand('show ip ospf rib')
                print(ret)
            except Exception as e:
                self.step.genInfo(e)
                if "telnet connection closed" in e:
                    self.cVR1.TelnetOpen()
                    self.cVR1.TelnetCommand('terminal length 0')

            type1 = self.vr1.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0133') + '/32'):
                    self.step.genInfo(' == Found VR1 has route 3.1.1.1. == ')
                    flag1 = 1

            if flag1 == 1:
                break
            else:
                count += 1
        if flag1 == 0:
            self.step.genInfo(' == Not find VR1 route 3.1.1.1. == ')
            assert_equal(flag1, '1')

        self.step.genInfo((" Check VR1 has " + lab_credentials.get('ip_0137') + "  "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR1.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr1.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0137') + '/32'):
                    self.step.genInfo(' == Found VR1 has route 3.4.1.1. == ')
                    flag1 = 1

            if flag1 == 1:
                break
            else:
                count += 1
        if flag1 == 0:
            self.step.genInfo(' == Not find VR1 route 3.4.1.1. == ')
            assert_equal(flag1, '1')

        ###############################################
        # Check SP1 route <redacted-ip> has correct tag number 3111       
        self.step.genStep((" Check SP1 route " + lab_credentials.get('ip_0133') + " has correct tag number 3111."))
        self.step.genStep(("Verify SP1 subnet table has " + lab_credentials.get('ip_0133') + "/32 with correct tag number."))
        tagnum = self.sp1.ChkTag((lab_credentials.get('ip_0133') + '/32'))
        if tagnum == '3111':
            self.step.genInfo(('== ' + lab_credentials.get('ip_0133') + '/32 has correct tag number : %s in SP1 subnet table ==') % tagnum)
        else:
            self.step.genInfo(('== ' + lab_credentials.get('ip_0133') + '/32 has wrong tag number : %s in SP1 subnet table ==') % tagnum)
            assert_equal(tagnum, '3111')

        ###############################################
        # Check SP2 <redacted-ip> tag number 1231
        self.step.genStep((" Check SP2 route " + lab_credentials.get('ip_0044') + " has correct tag number 1231."))
        self.step.genStep(("Verify SP2 subnet table has " + lab_credentials.get('ip_0044') + "/32 with correct tag number."))
        tagnum = self.sp2.ChkTag((lab_credentials.get('ip_0044') + '/32'))
        if tagnum == '1231':
            self.step.genInfo(('== ' + lab_credentials.get('ip_0044') + '/32 has correct tag number : %s in SP2 subnet table ==') % tagnum)
        else:
            self.step.genInfo(('== ' + lab_credentials.get('ip_0044') + '/32 has wrong tag number : %s in SP2 subnet table ==') % tagnum)
            assert_equal(tagnum, '1231')

        ###############################################
        # Check VR3, VR4, VR8 route <redacted-ip> tag number is 1231
        self.step.genStep(
            ("Verify VR3 has route " + lab_credentials.get('ip_0044') + "/32 does not have original tag number. It's tag number should be zero."))
        self.step.genInfo(("Verify VR3 route " + lab_credentials.get('ip_0044') + " tag 0 "))
        ret = self.cVR3.TelnetCommand('show ip ospf rib')
        print(ret)
        type1 = self.vr3.parse_VR_ospf_rib(ret)
        print(type1)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0044') + '/32'):
                if type1[x]['tag'] == '1231':
                    # if type1[x]['tag'] == '0':
                    self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0044') + ' tag 0. =='))
                else:
                    self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0044') + ' tag is NOT 0. =='))
                    assert_equal(type1[x]['tag'], '0')

        self.step.genStep(("Verify VR3 has route " + lab_credentials.get('ip_0045') + "/32 with tag number 0."))
        self.step.genInfo(("Verify VR3 route " + lab_credentials.get('ip_0045') + " tag 0 "))
        ret = self.cVR3.TelnetCommand('show ip ospf rib')
        print(ret)
        type1 = self.vr3.parse_VR_ospf_rib(ret)
        print(type1)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0045') + '/32'):
                if type1[x]['tag'] == '0':
                    self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0045') + ' tag 0. =='))
                else:
                    self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0045') + ' tag is NOT 0. =='))
                    assert_equal(type1[x]['tag'], '0')

        self.step.genStep(
            ("Verify VR4 has route " + lab_credentials.get('ip_0044') + "/32 does not have original tag number. The tag number should be 0."))
        self.step.genInfo(("Verify VR4 route " + lab_credentials.get('ip_0044') + " tag number 0"))
        ret = self.cVR4.TelnetCommand('show ip ospf rib')
        print(ret)
        type1 = self.vr4.parse_VR_ospf_rib(ret)
        print(type1)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0044') + '/32'):
                # if type1[x]['tag'] == '0':
                if type1[x]['tag'] == '1231':
                    self.step.genInfo((' == VR4 route ' + lab_credentials.get('ip_0044') + ' tag number 0. =='))
                else:
                    self.step.genInfo((' == VR4 route ' + lab_credentials.get('ip_0044') + ' tag is NOT 0. =='))
                    assert_equal(type1[x]['tag'], '0')

        self.step.genStep(("Verify VR4 has route " + lab_credentials.get('ip_0045') + "/32 with tag number 0."))
        self.step.genInfo(("Verify VR4 route " + lab_credentials.get('ip_0045') + " tag 0 "))
        ret = self.cVR4.TelnetCommand('show ip ospf rib')
        print(ret)
        type1 = self.vr4.parse_VR_ospf_rib(ret)
        print(type1)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0045') + '/32'):
                if type1[x]['tag'] == '0':
                    self.step.genInfo((' == VR4 route ' + lab_credentials.get('ip_0045') + ' tag 0. =='))
                else:
                    self.step.genInfo((' == VR4 route ' + lab_credentials.get('ip_0045') + ' tag is NOT 0. =='))
                    assert_equal(type1[x]['tag'], '0')

        self.step.genStep(("Verify VR8 has route " + lab_credentials.get('ip_0044') + "/32 has tag number 1231."))
        self.step.genInfo(("Verify VR8 route " + lab_credentials.get('ip_0044') + " tag 0 "))
        ret = self.cVR8.TelnetCommand('show ip ospf rib')
        print(ret)
        type1 = self.vr8.parse_VR_ospf_rib(ret)
        print(type1)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0044') + '/32'):
                # if type1[x]['tag'] == '0':
                if type1[x]['tag'] == '1231':
                    self.step.genInfo((' == VR8 route ' + lab_credentials.get('ip_0044') + ' tag 1231. =='))
                else:
                    self.step.genInfo((' == VR8 route ' + lab_credentials.get('ip_0044') + ' tag is NOT 1231. =='))
                    assert_equal(type1[x]['tag'], '1231')

        self.step.genStep(("Verify VR8 has route " + lab_credentials.get('ip_0045') + "/32 with tag number 0."))
        self.step.genInfo(("Verify VR8 route " + lab_credentials.get('ip_0045') + " tag 0 "))
        ret = self.cVR8.TelnetCommand('show ip ospf rib')
        print(ret)
        type1 = self.vr8.parse_VR_ospf_rib(ret)
        print(type1)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0045') + '/32'):
                if type1[x]['tag'] == '0':
                    self.step.genInfo((' == VR8 route ' + lab_credentials.get('ip_0045') + ' tag 0. =='))
                else:
                    self.step.genInfo((' == VR8 route ' + lab_credentials.get('ip_0045') + ' tag is NOT 0. =='))
                    assert_equal(type1[x]['tag'], '0')

        ###############################################
        # Check VR1 route <redacted-ip> tag number is 3111
        self.step.genStep(("Verify VR1 has route " + lab_credentials.get('ip_0133') + "/32 with tag number 3111."))
        self.step.genInfo(("Verify VR1 route " + lab_credentials.get('ip_0133') + " tag 3111 "))
        ret = self.cVR1.TelnetCommand('show ip ospf rib')
        print(ret)
        type1 = self.vr1.parse_VR_ospf_rib(ret)
        print(type1)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0133') + '/32'):
                # if type1[x]['tag'] == '0':
                if type1[x]['tag'] == '3111':
                    self.step.genInfo((' == VR1 route ' + lab_credentials.get('ip_0133') + ' tag 3111. =='))
                else:
                    self.step.genInfo((' == VR1 route ' + lab_credentials.get('ip_0133') + ' tag is NOT 3111. =='))
                    assert_equal(type1[x]['tag'], '3111')

        ##############################################
        # Change SP2 with VR8 from ospf to bgp
        self.step.genStep(" Change SP2 with VR8 from ospf to bgp. ")
        ret = self.cVR8.TelnetList(['config t', 'no router ospf 1', 'exit'])

        self.ospfc = ['no ospf interface wan1']
        self.sp2.config_SP_OSPF(self.ospfc)

        if self.beyond821:
            self.ospfc = ['bgp disable', 'bgp asn 2000', 'bgp neighbor %s remote-as 1000' % self.vr8_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.vr8_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.vr8_g2,
                          'bgp enable']
        else:
            self.ospfc = ['bgp disable', 'bgp asn 2000', 'bgp neighbor %s remote-as 1000 branch' % self.vr8_g2,
                          'bgp enable']
        self.sp2.config_SP_OSPF(self.ospfc)

        self.step.genStep((" Configed " + lab_credentials.get('ip_0291') + "/32 static route and redistribute to BGP in VR8. "))
        vrc2 = ['config t', ('ip route ' + lab_credentials.get('ip_0291') + ' 255.255.255.255 %s') % self.wanem2_eth2, 'exit']
        for x in vrc2:
            ret = self.cVR8.TelnetCommand(x)
            print(ret)

        self.step.genStep("Config VR8 BGP")
        vrc3 = ['config t', 'no router ospf 1', 'router bgp 1000', 'neighbor %s remote-as 2000' % self.sp2_wan1,
                'neighbor %s soft-reconfiguration inbound' % self.sp2_wan1, 'redistribute static', 'exit', 'exit']
        for x in vrc3:
            ret = self.cVR8.TelnetCommand(x)
            print(ret)

        self.step.genStep(" Check SP2 bgp is established with VR8.")
        bgpup = self.sp2.ChkBGPState(self.vr8_g2)
        if bgpup == 1:
            self.step.genInfo('== SP2 bgp with VR8 is up. ==')
        else:
            self.step.genInfo('== SP2 bgp with VR8 is NOT up. ==')
            # ret=self.cVR8.TelnetList(['write mem'])
            # time.sleep(5)
            # ret=self.cVR8.TelnetList(['reload'])
            # time.sleep(2)
            # ret=self.cVR8.TelnetList(['yes'])
            # self.step.genInfo("  Rebooting VR8  ........ " )
            # time.sleep(20)

            # self.spsessions[1]=self.__rebootSP(1)
            # out2 = self.spsessions[1].execute('show version')
            # self.step.genInfo(out2)
            # self.step.genInfo (" Is ecvb ?  %s" % self.spsessions[1])

            # self.step.genInfo(" Waiting for VR8 to boot up .... ")
            # time.sleep(240)
            self.spsessions[1].execute('config t')
            self.spsessions[1].execute('write mem')
            time.sleep(2)
            self.spsessions[1].execute('reboot')
            self.step.genInfo(" Waiting SP rebooting .... ")
            time.sleep(120)
            self.spsessions[1].close()
            self.step.genInfo(" value of : %s " % ApplianceSession(self.sps[1]))
            self.spsessions[1] = ApplianceSession(self.sps[1])
            self.step.genInfo(" Here is 2nd appliance show version ")
            out2 = self.spsessions[1].execute('show version')
            self.step.genInfo(out2)
            self.sp2 = OSPF_SP_lib(self.spsessions[1], self.sps)

            self.cVR8 = TelnetTools(self.IpAddr8, self.UserName8, self.PassWord8, self.Port8)
            self.vr8 = OSPF_VR_lib()
            self.cVR8.TelnetOpen()
            self.cVR8.TelnetCommand('terminal length 0')
            ret = self.cVR8.TelnetList(['show ip route'])
            self.step.genInfo(" Following is VR8 show ip route output ")
            self.step.genInfo(ret)

            bgpup = self.sp2.ChkBGPState(self.vr8_g2)
            if bgpup == 1:
                self.step.genInfo(' == SP2 bgp with VR8 is UP.')
            else:
                self.step.genInfo('== SP2 bgp with VR8 is NOT up. ==')
                assert_equal(bgpup, '1')

        ###############################################
        # Check SP2 has <redacted-ip> with source is bgp
        flag = self.sp2.SPRoute((lab_credentials.get('ip_0291') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0291') + "/32 in SP2 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0291') + "/32 in SP2 show subnet. == "))
            assert_equal(flag, '1')

        count = flag1 = flag2 = 0
        while count <= 10:
            time.sleep(10)
            print(" COUNT : %s" % count)
            self.subd = self.sp2.getSubnetTable()
            num = self.subd['RouteTotalNumber']
            print(num)
            for y in range(int(num)):
                if self.subd[y]['IP'] == (lab_credentials.get('ip_0291') + '/32'):
                    self.step.genInfo(('== Found ' + lab_credentials.get('ip_0291') + '/32 in SP2 subnet table =='))
                    flag1 = 1
                    bb1 = self.subd[y]['Details_A'].split(',')
                    print(bb1)

                    currverion = getApplianceVersion(self.spsessions[1], ret='first_3d_int')
                    if currverion == 817:
                        if bb1[0] == 'LRN_BGP/BR':
                            self.step.genInfo(('== ' + lab_credentials.get('ip_0291') + '/32 source is BGP in SP2 subnet table =='))
                            flag2 = 1
                            break
                    else:
                        if bb1[0] == 'LRN_BGP/EBGP':
                            self.step.genInfo(('== ' + lab_credentials.get('ip_0291') + '/32 source is BGP in SP2 subnet table =='))
                            flag2 = 1
                            break

            if flag1 == 1 and flag2 == 1:
                break
            count += 1
        if flag1 == 0:
            self.step.genInfo(('== NOT Found ' + lab_credentials.get('ip_0291') + '/32 in SP2 subnet table =='))
            assert_equal(flag1, 1)
        if flag2 == 0:
            self.step.genInfo(('== ' + lab_credentials.get('ip_0291') + '/32 has WRONG source in SP2 subnet table =='))
            assert_equal(flag2, 1)

        #######################################
        # Config SP2 redistribute bgp to ospf
        if self.beyond821:
            self.sp2.addRoutemap(self.sps[1], self.drive_data["rtmapname"][1], map_type="ospf-out", prio="10",
                                 src_proto="bgp", ospf_tag="8111", metric="0", ospf_rtype="1", action="permit")
        else:
            self.ospfc = ['ospf redistribute bgp', 'ospf redistribute route-type bgp 1',
                          'ospf redistribute metric bgp 0',
                          'ospf redistribute route-tag bgp 8111']
            self.sp2.config_SP_OSPF(self.ospfc)

        #######################################
        # Check <redacted-ip> is in VR3, and VR4
        self.step.genInfo((" Check VR3 has " + lab_credentials.get('ip_0291') + "  "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR3.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr3.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0291') + '/32'):
                    self.step.genInfo(' == Found VR3 has route 8.1.1.1. == ')
                    flag1 = 1

            if flag1 == 1:
                break
            else:
                count += 1
        if flag1 == 0:
            self.step.genInfo(' == Not find VR3 route 8.1.1.1. == ')
            assert_equal(flag1, '1')

        self.step.genInfo((" Check VR4 has " + lab_credentials.get('ip_0291') + "  "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR4.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr4.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0291') + '/32'):
                    self.step.genInfo(' == Found VR4 has route 8.1.1.1. == ')
                    flag1 = 1

            if flag1 == 1:
                break
            else:
                count += 1
        if flag1 == 0:
            self.step.genInfo(' == Not find VR4 route 8.1.1.1. == ')
            assert_equal(flag1, '1')

        #######################################
        # Check VR3, VR4 route <redacted-ip> have type E2, tag 8111
        self.step.genStep(("Verify VR3 route " + lab_credentials.get('ip_0291') + " is E1. "))
        ret = self.cVR3.TelnetCommand('show ip route')
        type1 = self.vr3.parse_VR_route_table(ret)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0291')):
                if type1[x]['type_1'] == 'E1':
                    self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0291') + ' is E1. =='))
                else:
                    self.step.genInfo((" == VR3 route " + lab_credentials.get('ip_0291') + " is NOT E1. == "))
                    assert_equal(type1[x]['type_1'], 'E1')

        self.step.genStep(("Verify VR4 route " + lab_credentials.get('ip_0291') + " is E1. "))
        ret = self.cVR4.TelnetCommand('show ip route')
        type1 = self.vr4.parse_VR_route_table(ret)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0291')):
                if type1[x]['type_1'] == 'E1':
                    self.step.genInfo((' == VR4 route ' + lab_credentials.get('ip_0291') + ' is E1. =='))
                else:
                    self.step.genInfo((" == VR4 route " + lab_credentials.get('ip_0291') + " is NOT E1. == "))
                    assert_equal(type1[x]['type_1'], 'E1')

        self.step.genStep(("Verify VR3 route " + lab_credentials.get('ip_0291') + " tag number is 8111. "))
        ret = self.cVR3.TelnetCommand('show ip ospf rib')
        print(ret)
        type1 = self.vr3.parse_VR_ospf_rib(ret)
        print(type1)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0291') + '/32'):
                if type1[x]['tag'] == '8111':
                    self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0291') + ' tag 8111. =='))
                else:
                    self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0291') + ' tag is NOT 8111. =='))
                    assert_equal(type1[x]['tag'], '8111')

        self.step.genStep(("Verify VR4 route " + lab_credentials.get('ip_0291') + " tag number is 8111. "))
        ret = self.cVR4.TelnetCommand('show ip ospf rib')
        print(ret)
        type1 = self.vr4.parse_VR_ospf_rib(ret)
        print(type1)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0291') + '/32'):
                if type1[x]['tag'] == '8111':
                    self.step.genInfo((' == VR4 route ' + lab_credentials.get('ip_0291') + ' tag 8111. =='))
                else:
                    self.step.genInfo((' == VR4 route ' + lab_credentials.get('ip_0291') + ' tag is NOT 8111. =='))
                    assert_equal(type1[x]['tag'], '8111')

        #######################################
        # Config a static route in SP2 and redistribute to ospf
        self.step.genStep(("Config SP2 static route " + lab_credentials.get('ip_0098') + " and redistribute it to ospf."))
        self.ospfc = [('subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s') % self.vr4_g1,
                      ('subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s advertize enable') % self.vr4_g1,
                      ('subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s advertize-bgp disable') % self.vr4_g1,
                      ('subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s advertize-ospf enable') % self.vr4_g1,
                      ('subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s metric 50') % self.vr4_g1]
        self.sp2.config_SP_OSPF(self.ospfc)

        # subnet <redacted-ip>/32 nexthop %s advertize-bgp disable       #default_rtmap_bgp_outbound_br
        if self.beyond821:
            self.sp2.addRoutemap(self.sps[1], self.drive_data["rtmapname"][2], map_type="bgp-out", prio="10",
                                 src_proto="local", match_prefix=(lab_credentials.get('ip_0098') + "/32"), action="deny")

        self.ospfc = [('subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s exclude disable') % self.vr4_g1,
                      ('subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s dir any') % self.vr4_g1]
        self.sp2.config_SP_OSPF(self.ospfc)

        # Config SP2 redistribute static route to OSPF.
        self.step.genStep(("Config SP2 redistribute " + lab_credentials.get('ip_0098') + " static route to ospf "))
        if self.beyond821:
            self.sp2.addRoutemap(self.sps[1], self.drive_data["rtmapname"][1], map_type="ospf-out", prio="9",
                                 src_proto="local", ospf_rtype="1", action="permit")
        else:
            self.ospfc = ['ospf redistribute local']
            self.sp2.config_SP_OSPF(self.ospfc)
        time.sleep(5)
        #######################################
        # Check VR3 and VR4 have <redacted-ip> and metric is 50
        self.step.genStep("Verify VR3 route 1.5.5.5. ")
        count = flag1 = 0
        while count <= 10:
            ret = self.cVR3.TelnetCommand('show ip route')
            type1 = self.vr3.parse_VR_route_table(ret)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0098')):
                    self.step.genInfo(' == Found VR3 route 1.5.5.5. ==')
                    flag1 = 1
                    break
            if flag1 == 0:
                count += 1
            else:
                break
        if flag1 == 0:
            self.step.genInfo(" == Not Find VR3 route 1.5.5.5. == ")
            assert_equal(flag1, '1')

        self.step.genStep(("Verify VR3 " + lab_credentials.get('ip_0098') + "/32 has new metric number 50. "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR3.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr3.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0098') + '/32'):
                    if type1[x]['Cost'] == '51':
                        self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0098') + '/32 cost is 50. == '))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0098') + '/32 cost is NOT 50. == '))
                        assert_equal(type1[x]['Cost'], '50')
            if flag1 == 1:
                break
            else:
                count += 1

        self.step.genStep(("Verify VR4 " + lab_credentials.get('ip_0098') + "/32 has new metric number 50. "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR4.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr4.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0098') + '/32'):
                    if type1[x]['Cost'] == '51':
                        self.step.genInfo((' == VR4 route ' + lab_credentials.get('ip_0098') + '/32 cost is 50. == '))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VR4 route ' + lab_credentials.get('ip_0098') + '/32 cost is NOT 50. == '))
                        assert_equal(type1[x]['Cost'], '50')
            if flag1 == 1:
                break
            else:
                count += 1

        #################################
        # Config local redistribute to ospf metric 70, tag 7071
        if self.beyond821:
            self.sp2.addRoutemap(self.sps[1], self.drive_data["rtmapname"][1], map_type="ospf-out", prio="7",
                                 src_proto="local", ospf_tag="7071", metric="70", action="permit")
        else:
            self.ospfc = ['ospf redistribute metric local 70', 'ospf redistribute route-tag local 7071']
            self.sp2.config_SP_OSPF(self.ospfc)

        #################################
        # Verify VR3, VR4 router <redacted-ip> has metric 70, tag 7071
        time.sleep(10)
        self.step.genStep(("Verify VR3 " + lab_credentials.get('ip_0098') + "/32 has new metric number 70. "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR3.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr3.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0098') + '/32'):
                    if type1[x]['Cost'] == '70':
                        self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0098') + '/32 cost is 70. == '))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0098') + '/32 cost is NOT 70. == '))
                        assert_equal(type1[x]['Cost'], '70')
            if flag1 == 1:
                break
            else:
                count += 1

        self.step.genStep(("Verify VR4 " + lab_credentials.get('ip_0098') + "/32 has new metric number 70. "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR4.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr4.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0098') + '/32'):
                    if type1[x]['Cost'] == '70':
                        self.step.genInfo((' == VR4 route ' + lab_credentials.get('ip_0098') + '/32 cost is 70. == '))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VR4 route ' + lab_credentials.get('ip_0098') + '/32 cost is NOT 70. == '))
                        assert_equal(type1[x]['Cost'], '70')
            if flag1 == 1:
                break
            else:
                count += 1

        # subnet <redacted-ip>/32 nexthop %s advertize-bgp disable, VR8 should not have <redacted-ip>
        """
        self.step.genStep("Verify VR8 route <redacted-ip> metric is 50 ")
        ret = self.cVR8.TelnetCommand('show ip route')
        print ret
        type1 = self.vr8.parse_VR_route_table(ret)
        print type1
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == '<redacted-ip>':
                num1 = type1[x]['metric']
                m = re.search(r'\/(\d+)', num1)
                if m != None:
                    print m.group(1)
                    if m.group(1) == '50':
                        self.step.genInfo(' == VR8 route <redacted-ip> metric is 50. ==')
                    else:
                        self.step.genInfo(' == VR8 route <redacted-ip> metric is NOT 50. ==')
                        self.step.genInfo(' VR8 <redacted-ip> metric : %s ' % m.group(1))
                        assert_equal(m.group(1), '50')

        self.step.genStep("Verify VR8 route <redacted-ip> metric is 70 ")
        ret = self.cVR8.TelnetCommand('show ip route')
        print ret
        type1 = self.vr8.parse_VR_route_table(ret)
        print type1
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == '<redacted-ip>':
                num1 = type1[x]['metric']
                m = re.search(r'\/(\d+)', num1)
                if m != None:
                    print m.group(1)
                    if m.group(1) == '70':
                        self.step.genInfo(' == VR8 route <redacted-ip> metric is 70. ==')
                    else:
                        self.step.genInfo(' == VR8 route <redacted-ip> metric is NOT 70. ==')
                        self.step.genInfo(' VR8 <redacted-ip> metric : %s ' % m.group(1))
                        assert_equal(m.group(1), '70')
        """
        self.step.genStep(("Verify VR8 doesn't have route " + lab_credentials.get('ip_0098')))
        ret = self.cVR8.TelnetCommand('show ip route')
        print(ret)
        type1 = self.vr8.parse_VR_route_table(ret)
        print(type1)
        num = type1['Total']
        tagx = 0
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0098')):
                tagx = 1
        if tagx == 1:
            self.step.genInfo(' == VR8 should not have route 1.5.5.5. ==')
            assert_equal(tagx, 0)
        else:
            assert_equal(tagx, 0)

        #########################################
        # Verify VR3, VR4 router <redacted-ip> has metric 70, tag 7071
        self.step.genStep(("Verify VR3 route " + lab_credentials.get('ip_0098') + " tag number is 7071. "))
        ret = self.cVR3.TelnetCommand('show ip ospf rib')
        print(ret)
        type1 = self.vr3.parse_VR_ospf_rib(ret)
        print(type1)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0098') + '/32'):
                if type1[x]['tag'] == '7071':
                    self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0098') + ' tag 7071. =='))
                else:
                    self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_0098') + ' tag is NOT 7071. =='))
                    assert_equal(type1[x]['tag'], '7071')

        self.step.genStep(("Verify VR4 route " + lab_credentials.get('ip_0098') + " tag number is 7071. "))
        ret = self.cVR4.TelnetCommand('show ip ospf rib')
        print(ret)
        type1 = self.vr4.parse_VR_ospf_rib(ret)
        print(type1)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0098') + '/32'):
                if type1[x]['tag'] == '7071':
                    self.step.genInfo((' == VR4 route ' + lab_credentials.get('ip_0098') + ' tag 7071. =='))
                else:
                    self.step.genInfo((' == VR4 route ' + lab_credentials.get('ip_0098') + ' tag is NOT 7071. =='))
                    assert_equal(type1[x]['tag'], '7071')

        # Config a static route in SP2 and redistribute to bgp
        self.step.genStep(("Config SP1 static route " + lab_credentials.get('ip_0098') + " and redistribute it to bgp."))
        self.ospfc = [('subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s') % self.vr4_g1,
                      ('subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s advertize enable') % self.vr4_g1,
                      ('subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s advertize-bgp enable') % self.vr4_g1,
                      ('subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s advertize-ospf disable') % self.vr4_g1,
                      ('subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s metric 50') % self.vr4_g1]
        self.sp2.config_SP_OSPF(self.ospfc)
        if self.beyond821:
            # 'subnet <redacted-ip>/32 nexthop %s advertize-bgp enable'
            self.sp2.addRoutemap(self.sps[1], self.drive_data["rtmapname"][2], map_type="bgp-out", prio="10",
                                 src_proto="local", match_prefix=(lab_credentials.get('ip_0098') + "/32"), action="permit")
            # 'subnet <redacted-ip>/32 nexthop %s advertize-ospf disable'
            self.sp2.addRoutemap(self.sps[1], self.drive_data["rtmapname"][1], map_type="ospf-out", prio="7",src_proto="local", match_prefix=(lab_credentials.get('ip_0098') + "/32"), action="deny")
        time.sleep(20)
        #########################################
        # Check VR8 has route <redacted-ip>
        self.step.genStep("Verify VR8 route 1.5.5.5. ")
        count = flag1 = 0
        while count <= 5:
            time.sleep(10)
            ret = self.cVR8.TelnetCommand('show ip route')
            type1 = self.vr8.parse_VR_route_table(ret)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0098')):
                    self.step.genInfo(' == Found VR8 route 1.5.5.5. ==')
                    flag1 = 1
                    break
            if flag1 == 0:
                count += 1
            else:
                break
        if flag1 == 0:
            self.step.genInfo(" == VR8 should NOT have route 1.5.5.5. == ")
            assert_equal(flag1, '1')

        # Check VR8 route <redacted-ip> has metric 50
        self.step.genStep(("Verify VR8 route " + lab_credentials.get('ip_0098') + " metric is 50 "))
        ret = self.cVR8.TelnetCommand('show ip route')
        print(ret)
        type1 = self.vr8.parse_VR_route_table(ret)
        print(type1)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0098')):
                num1 = type1[x]['metric']
                m = re.search(r'\/(\d+)', num1)
                if m != None:
                    print(m.group(1))
                    if m.group(1) == '50':
                        self.step.genInfo((' == VR8 route ' + lab_credentials.get('ip_0098') + ' metric is 50. =='))
                    else:
                        self.step.genInfo((' == VR8 route ' + lab_credentials.get('ip_0098') + ' metric is NOT 50. =='))
                        self.step.genInfo((' VR8 ' + lab_credentials.get('ip_0098') + ' metric : %s ') % m.group(1))
                        assert_equal(m.group(1), '50')

        # Check VR3 and VR4 have no route <redacted-ip>
        time.sleep(5)
        flag1 = 0
        self.step.genStep("Verify VR3 has NO route 1.5.5.5. ")
        ret = self.cVR3.TelnetCommand('show ip route')
        print(ret)
        type1 = self.vr3.parse_VR_route_table(ret)
        print(type1)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0098')):
                flag1 = 1
                break
        if flag1 == 1:
            self.step.genInfo((" FOUND VR3 has route " + lab_credentials.get('ip_0098') + ", VR3 should not have 1.5.5.5."))
            assert_equal(flag1, '0')
        else:
            self.step.genInfo((" == VR3 not have " + lab_credentials.get('ip_0098') + ", it is correct. == "))

        flag1 = 0
        self.step.genStep("Verify VR4 has NO route 1.5.5.5. ")
        ret = self.cVR4.TelnetCommand('show ip route')
        print(ret)
        type1 = self.vr4.parse_VR_route_table(ret)
        print(type1)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0098')):
                flag1 = 1
                break
        if flag1 == 1:
            self.step.genInfo((" FOUND VR4 has route " + lab_credentials.get('ip_0098') + ", VR4 should not have 1.5.5.5."))
            assert_equal(flag1, '0')
        else:
            self.step.genInfo((" == VR4 not have " + lab_credentials.get('ip_0098') + ", it is correct. == "))

    def __rebootSP(self, sphandle):
        self.spsessions[0] = sphandle
        self.spsessions[0].execute('config t')
        self.spsessions[0].execute('write mem')
        time.sleep(2)
        self.spsessions[0].execute('reboot')
        self.step.genInfo(" Waiting SP rebooting .... ")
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
        ret = self.cVR1.TelnetList(['config t', 'no router ospf 1'])
        ret = self.cVR2.TelnetList(['config t', 'no router bgp 100'])
        ret = self.cVR3.TelnetList(['config t', 'no router ospf 1'])
        ret = self.cVR4.TelnetList(['config t', 'no router ospf 1'])
        ret = self.cVR8.TelnetList(['config t', 'no router bgp 1000'])
        self.ospfc = ['system auto-subnet ospf-redistribute disable', 'system auto-subnet bgp-redistribute disable',
                      'no ospf interface lan0']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system auto-subnet bgp-redistribute disable', 'no ospf redistribute subnet-shared',
                      'no ospf interface lan0']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['ospf redistribute metric shared 0', 'ospf redistribute route-tag shared 0',
                      'ospf redistribute route-type shared 2', 'no ospf interface lan0', 'no ospf redistribute bgp',
                      'no bgp neighbor %s' % self.vr2_g1, 'no bgp asn 200', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['ospf redistribute route-type bgp 2', 'ospf redistribute metric bgp 0',
                      'ospf redistribute route-tag bgp 0', 'no ospf interface lan0', 'no ospf redistribute bgp',
                      'no bgp neighbor %s' % self.vr2_g1, 'no bgp asn 200', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['ospf redistribute metric local 0', 'ospf redistribute route-tag local 0',
                      'ospf redistribute route-type local 2', 'no ospf redistribute local']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['ospf redistribute metric bgp 0', 'ospf redistribute route-tag bgp 0',
                      'ospf redistribute route-type bgp 2', 'no ospf redistribute bgp']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system auto-subnet ospf-redistribute disable', 'system auto-subnet bgp-redistribute disable',
                      'no ospf interface lan0']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system auto-subnet bgp-redistribute disable', 'no ospf redistribute subnet-shared',
                      'no bgp redistribute subnet-shared']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['ospf redistribute metric shared 0', 'ospf redistribute route-tag shared 0',
                      'ospf redistribute route-type shared 2', 'no ospf redistribute subnet-shared',
                      'no ospf interface lan0', 'no ospf interface wan1', 'ospf disable']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['ospf redistribute route-type bgp 2', 'ospf redistribute metric bgp 0',
                      'ospf redistribute route-tag bgp 0', 'no ospf interface lan0', 'no ospf redistribute bgp',
                      'no bgp neighbor %s' % self.vr8_g2, 'no bgp asn 2000', 'bgp disable']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no ospf redistribute local', ('no subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s') % self.vr4_g1]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.cVR1.TelnetClose()
        self.cVR2.TelnetClose()
        self.cVR3.TelnetClose()
        self.cVR4.TelnetClose()
        self.cVR8.TelnetClose()
        self.spsessions[0].close()
        self.spsessions[1].close()
