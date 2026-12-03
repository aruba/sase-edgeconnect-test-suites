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
    pytest.mark.ospf_mini_regression,
    pytest.mark.ospf_vlan_advertise_to_eachotherRegTB,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.vlanp
]
class TestVlan_OSPF_advertise_to_eachother_on_RegTB(TestCase):
    """
    VXOA-45739: Verify SP multiple vlan ospf with vr1, vr2, vr3, and learns ospf routes and keep these routes with original tag, advertise out these route with original tag too.
    author: cchao
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.step.genInfo(" TestCase: Vlan_ospf_advertise_to_eachother.py ")
        self.step.genInfo(
            " Configed SP1 lan0 vlan 10, lan1 vlan 20, wan0 vlan 30 are ospf area 0, VR1 redistribute static routes to ospf.")
        self.step.genInfo(
            " SP1 learns these static routes from VR1, SP1 shows these routes with correct source and still keep tag number.")
        self.step.genInfo(
            " SP1 advertise these route out to VR2 and VR3, check VR2 has these routes with correct tag number. ")
        self.step.genInfo(" Check VR3 has them with correct tag number.")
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
        self.beyond830 = compareApplianceVersion(self.spsessions[0], "8.3.0")

    def test_vlan_ospf_advertiseto_eachotherRegTB(self):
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

        self.step.genStep(" Config ospf in VR2. ")
        vrc1 = ['config t', 'router ospf 1', 'router-id %s' % self.vr2RouterId,
                ('network %s 0.0.0.255 area 0') % self.lan1_zero, 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR2.TelnetCommand(x)
            print(ret)

        self.step.genStep(" Config SP1 vlan20 on lan1, it will be lan1.20.")
        self.ospfc = ['no system router rtr2', 'system router rtr2 create interface lan1 lan',
                      'system router rtr2 ip %s /24 nexthop %s vlan 20' % (self.sp1_lan1, self.vra2_g1)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep("Config SP1 lan1.20 ospf area 0")
        self.ospfc = [('ospf interface lan1.20 area 0.0.0.0')]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.step.genStep("Verify SP1, VR2 ospf is established ")
        self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr2RouterId)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr2RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr2RouterId)
            assert_equal(self.isup, 'yes')

        self.step.genStep(" Config VR3 vlan 30 on gig 1. ")
        vrc1 = ['config t', 'interface gig 2', ('no ip address %s 255.255.255.0') % self.vra5_g2, 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR3.TelnetCommand(x)
            print(ret)

        vrc1 = ['config t', 'int gig 2.30', 'encapsulation dot1Q 30', ('ip address %s 255.255.255.0') % self.vra5_g2,
                'exit', 'exit']
        for x in vrc1:
            ret = self.cVR3.TelnetCommand(x)
            print(ret)

        self.step.genStep(" Config ospf in VR3. ")
        vrc1 = ['config t', 'router ospf 1', 'router-id %s' % self.vr3RouterId,
                ('network %s 0.0.0.255 area 0') % self.wan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR3.TelnetCommand(x)
            print(ret)

        self.step.genStep(" Config SP1 vlan30 on wan0, it will be wan0.30.")
        self.ospfc = ['no system router rtr3', 'system router rtr3 create interface wan0 wan',
                      'system router rtr3 ip %s /24 nexthop %s vlan 30' % (self.sp1_wan0, self.vra5_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep("Config SP1 wan0.30 ospf area 0")
        self.ospfc = [('ospf interface wan0.30 area 0.0.0.0')]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.step.genStep("Verify SP1, VR3 ospf is established ")
        self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr3RouterId)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr3RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr3RouterId)
            assert_equal(self.isup, 'yes')

        self.step.genStep(("Config " + lab_credentials.get('ip_0044') + " tag 1231 route and " + lab_credentials.get('ip_0045') + " no tag route in VR1 "))
        vrc1 = ['config t', ('ip route ' + lab_credentials.get('ip_0044') + ' 255.255.255.255 %s tag 1231') % self.tga1_eth1,
                ('ip route ' + lab_credentials.get('ip_0045') + ' 255.255.255.255 %s') % self.tga1_eth1, 'router ospf 1', 'redistribute static', 'exit',
                'exit']
        for x in vrc1:
            ret = self.cVR1.TelnetCommand(x)
            print(ret)

        flag1 = flag2 = count = 0
        self.step.genStep(("Verify SP1 subnet table has " + lab_credentials.get('ip_0044') + "/32 with source is OSPF. "))
        flag = self.sp1.SPRoute((lab_credentials.get('ip_0044') + '/32'))

        while count <= 10:
            time.sleep(10)
            print(" COUNT : %s" % count)
            self.subd = self.sp1.getSubnetTable()
            num = self.subd['RouteTotalNumber']
            print(num)
            for y in range(int(num)):
                if self.subd[y]['IP'] == (lab_credentials.get('ip_0044') + '/32'):
                    self.step.genInfo(('== Found ' + lab_credentials.get('ip_0044') + '/32 in SP1 subnet table =='))
                    flag1 = 1
                    if self.beyond830:
                        bb1 = self.subd[y]['Details_B'].split(',')
                    else:
                        bb1 = self.subd[y]['Details_A'].split(',')
                    print(bb1)
                    if bb1[0] == 'LRN_OSPF':
                        self.step.genInfo(('== ' + lab_credentials.get('ip_0044') + '/32 source is OSPF in SP1 subnet table =='))
                        flag2 = 1
                        break
            if flag1 == 1 and flag2 == 1:
                break
            count += 1
        if flag1 == 0:
            self.step.genInfo(('== NOT Found ' + lab_credentials.get('ip_0044') + '/32 in SP1 subnet table =='))
            assert_equal(flag1, 1)
        if flag2 == 0:
            self.step.genInfo(('== ' + lab_credentials.get('ip_0044') + '/32 has WRONG source in SP1 subnet table =='))
            assert_equal(flag2, 1)

        self.step.genStep(("Verify SP1 subnet table has " + lab_credentials.get('ip_0044') + "/32 with correct tag number."))
        tagnum = self.sp1.ChkTag((lab_credentials.get('ip_0044') + '/32'))
        if tagnum == '1231':
            self.step.genInfo(('== ' + lab_credentials.get('ip_0044') + '/32 has correct tag number : %s in SP1 subnet table ==') % tagnum)
        else:
            self.step.genInfo(('== ' + lab_credentials.get('ip_0044') + '/32 has wrong tag number : %s in SP1 subnet table ==') % tagnum)
            assert_equal(tagnum, '1231')

        self.step.genStep((" Verify SP1 subnet table has " + lab_credentials.get('ip_0045') + "/32."))
        flag = self.sp1.SPRoute((lab_credentials.get('ip_0045') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0045') + "/32 in SP1 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0045') + "/32 in SP1 show subnet. == "))
            assert_equal(flag, '1')

        self.step.genStep(("Verify SP1 subnet table has " + lab_credentials.get('ip_0045') + "/32 with no tag number."))
        tagnum = self.sp1.ChkTag((lab_credentials.get('ip_0045') + '/32'))
        if tagnum == '0':
            self.step.genInfo(('== ' + lab_credentials.get('ip_0045') + '/32 has correct tag number : %s in SP1 subnet table ==') % tagnum)
        else:
            self.step.genInfo(('== ' + lab_credentials.get('ip_0045') + '/32 has wrong tag number : %s in SP1 subnet table ==') % tagnum)
            assert_equal(tagnum, '0')

        self.step.genStep(" Verify VR2 received 1.2.3.1.")
        count = 0
        while count <= 5:
            time.sleep(10)
            ret = self.cVR2.TelnetCommand('show ip route')
            print('\n')
            print(ret)
            print('\n')
            ret1 = self.vr2.parse_VR_route_table_vlan(ret)
            print(ret1)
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

        self.step.genStep(("Verify VR2 " + lab_credentials.get('ip_0044') + "/32 has original tag number. "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR2.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr2.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0044') + '/32'):
                    if type1[x]['tag'] == '1231':
                        self.step.genInfo((' == VR2 route ' + lab_credentials.get('ip_0044') + ' tag original number 1231. =='))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VR2 route ' + lab_credentials.get('ip_0044') + ' tag is NOT 1231. =='))
                        self.step.genInfo((' VR2 route ' + lab_credentials.get('ip_0044') + ' : %s ') % type1[x]['tag'])
                        assert_equal(type1[x]['tag'], '1231')
            if flag1 == 1:
                break
            else:
                count += 1
                self.step.genInfo((" The count for finding " + lab_credentials.get('ip_0044') + " original tag num: %s ") % count)

        self.step.genStep((" Verify VR2 received " + lab_credentials.get('ip_0045') + "/32"))
        count = 0
        while count <= 5:
            time.sleep(10)
            ret = self.cVR2.TelnetCommand('show ip route')
            print('\n')
            print(ret)
            print('\n')
            ret1 = self.vr2.parse_VR_route_table_vlan(ret)
            print(ret1)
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

        self.step.genStep(("Verify VR2 " + lab_credentials.get('ip_0045') + "/32 tag number is zero. "))
        count = flag1 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR2.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr2.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0045') + '/32'):
                    if type1[x]['tag'] == '0':
                        self.step.genInfo((' == VR2 route ' + lab_credentials.get('ip_0045') + ' tag number is zero. =='))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VR2 route ' + lab_credentials.get('ip_0045') + ' tag is NOT 0. =='))
                        self.step.genInfo((' VR2 route ' + lab_credentials.get('ip_0045') + ' : %s ') % type1[x]['tag'])
                        assert_equal(type1[x]['tag'], '0')
            if flag1 == 1:
                break
            else:
                count += 1
                self.step.genInfo((" The count for finding " + lab_credentials.get('ip_0045') + " tag num: %s ") % count)

    def tearDown(self):
        ret = self.cVR1.TelnetList(['config t', 'no router ospf 1', 'no interface gig 1.10', 'exit'])
        ret = self.cVR1.TelnetList(
            ['config t', 'inter gig 1', ('ip address %s 255.255.255.0') % self.vra1_g1, 'exit', 'exit'])
        ret = self.cVR2.TelnetList(['config t', 'no router ospf 1', 'no interface gig 1.20', 'exit'])
        ret = self.cVR2.TelnetList(
            ['config t', 'inter gig 1', ('ip address %s 255.255.255.0') % self.vra2_g1, 'exit', 'exit'])
        ret = self.cVR3.TelnetList(['config t', 'no router ospf 1', 'no interface gig 2.30', 'exit'])
        ret = self.cVR3.TelnetList(
            ['config t', 'inter gig 2', ('ip address %s 255.255.255.0') % self.vra5_g2, 'exit', 'exit'])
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
        self.cVR1.TelnetClose()
        self.cVR2.TelnetClose()
        self.cVR3.TelnetClose()
        self.spsessions[0].close()
