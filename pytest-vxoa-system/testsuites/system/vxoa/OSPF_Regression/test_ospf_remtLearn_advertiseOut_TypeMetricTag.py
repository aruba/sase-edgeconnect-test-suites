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
    pytest.mark.ospf_remtLearn_adverOutAllRegTB,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.firsth
]
class TestOspf_remtLearn_advertiseOut_TypeMetricTagRegTB(TestCase):
    """
    VXOA-32183: Verify SP1 learns ospf routes from different areas, SP1 advertise out these ospf routes to SP2, SP2 redistribute these routes to its ospf neighbor with configed metric number and type and tag, check SP2 is doing correctly.
    author: cchao
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.step.genInfo(" TestCase: ospf_remtLearn_advertiseOut_TypeMetricTag.py ")
        self.step.genInfo((" Through tunnel SP2 learns ospf " + lab_credentials.get('ip_0119') + "/32 and " + lab_credentials.get('ip_0120') + "/32 routes from SP1."))
        self.step.genInfo((" SP1 learns ospf " + lab_credentials.get('ip_0119') + "/32 from area 0 and " + lab_credentials.get('ip_0120') + "/32 from area 2. "))
        self.step.genInfo(
            (" SP2 advertise " + lab_credentials.get('ip_0119') + "/32 out to VR2 with configed metric 39 and type E1 and tag 225577, check VR2 has " + lab_credentials.get('ip_0119') + "/32 has metric 39 and type E1 and tag 225577. "))
        self.step.genInfo(
            (" SP2 advertise " + lab_credentials.get('ip_0120') + "/32 out to VR2 with configed metric 39 and type E1 and tag 225577, check VR2 has " + lab_credentials.get('ip_0120') + "/32 has metric 39 and type E1 and tag 225577. "))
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
        print(len(vrs))
        print("   %%%   ")
        IpAddr1 = vrs[0]['mgmt_addr']
        self.step.genInfo(" The VR1 telnet ip: %s" % IpAddr1)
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
        testbed = unittest_globals.UnitTestGlobals.getTestbed()
        vrs = testbed.VRs()
        print("   %%%   ")
        pp = pprint.PrettyPrinter(indent=4)
        pp.pprint(vrs)
        print(len(vrs))
        print("   %%%   ")
        IpAddr2 = vrs[2]['mgmt_addr']
        self.step.genInfo(" The VR2 telnet ip: %s " % IpAddr2)
        UserName2 = vrs[2]['login']
        PassWord2 = vrs[2]['password']
        Port2 = 23
        self.cVR2 = TelnetTools(IpAddr2, UserName2, PassWord2, Port2)
        self.vr2 = OSPF_VR_lib()
        self.vrnum2 = self.vr2.getVRNum(vrs[2]['name'])
        self.cVR2.TelnetOpen()
        self.cVR2.TelnetCommand('terminal length 0')
        self.vr2RouterId = '100.1.1.' + self.vrnum2
        print(" self.vr2RouterId : %s" % self.vr2RouterId)

        self.vxoa_version = getApplianceVersion(self.spsessions[0], "full")
        self.version821 = self.vxoa_version.startswith('8.2.1')
        self.beyond821 = compareApplianceVersion(self.spsessions[0], "8.2.1")

    def test_ospfV_remtLearn_advertiseOut_TypeMetricTagRegTB(self):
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

        self.step.genStep((" Config VR1 loopback 1 interface " + lab_credentials.get('ip_0119') + " 255.255.255.255. "))
        vrc1 = ['config t', 'interface loop 1', ('ip address ' + lab_credentials.get('ip_0119') + ' 255.255.255.255'), 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR1.TelnetCommand(x)
            print(ret)

        self.step.genStep((" Config VR1 loopback 2 interface " + lab_credentials.get('ip_0120') + " 255.255.255.255. "))
        vrc1 = ['config t', 'interface loop 2', ('ip address ' + lab_credentials.get('ip_0120') + ' 255.255.255.255'), 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR1.TelnetCommand(x)
            print(ret)

        self.step.genStep((" Config VR1 " + lab_credentials.get('ip_0119') + " in ospf area 0, VR1 " + lab_credentials.get('ip_0120') + " in ospf area 2 "))
        vrc1 = ['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum1,
                ('network %s 0.0.0.255 area 0') % self.lan0_zero, ('network ' + lab_credentials.get('ip_0119') + ' 0.0.0.0 area 0'),
                ('network ' + lab_credentials.get('ip_0120') + ' 0.0.0.0 area 2'), 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR1.TelnetCommand(x)
            print(ret)

        self.step.genStep("Config SP1 ospf area 0 and enable subnet share ospf routes.")
        self.ospfc = ['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'ospf enable',
                      'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared',
                      ('ospf interface lan0 area 0.0.0.0'), 'system auto-subnet ospf-redistribute enable']
        self.sp1.config_SP_OSPF(self.ospfc)
        if self.beyond821:
            self.step.genStep(" Config SP redistribute ospf,bgp routes to peer.")
            self.sp1.createRoutemapSub(self.sps[0], self.drive_data["rtmapname"][0], map_type="subshare-out",
                                       action="permit")
            self.sp2.createRoutemapSub(self.sps[1], self.drive_data["rtmapname"][0], map_type="subshare-out",
                                       action="permit")
            self.spsessions[0].execute('system auto-subnet route-map %s outbound' % self.drive_data["rtmapname"][0])
            self.spsessions[1].execute('system auto-subnet route-map %s outbound' % self.drive_data["rtmapname"][0])
        self.ninfo = self.sp1.getOSPFNeighbor_Info()
        self.step.genStep("Verify SP1, VR1 ospf is established ")
        # self.isup=self.sp1.ChkOSPFNeighbor_State(self.ninfo, self.vr1RouterId)
        self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr1RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr1RouterId)
            assert_equal(self.isup, 'yes')

        self.step.genStep("Config VR2 ospf area 0")
        vrc1 = ['config t', 'no router ospf 1', 'router ospf 1', 'router-id %s' % self.vr2RouterId,
                ('network %s 0.0.0.255 area 0.0.0.0') % self.sp2lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR2.TelnetCommand(x)
            print(ret)
        self.step.genStep("Config SP2 ospf area 0.")
        self.ospfc = ['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sp2routerid, 'ospf enable',
                      'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared',
                      ('ospf interface lan0 area 0.0.0.0')]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ninfo = self.sp2.getOSPFNeighbor_Info()
        self.step.genStep("Verify SP2, VR2 ospf is established ")
        # self.isup=self.sp2.ChkOSPFNeighbor_State(self.ninfo, self.vr2RouterId)
        self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr2RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr2RouterId)
            assert_equal(self.isup, 'yes')

        self.step.genStep("Config SP2  redistribute subnet shared to ospf .")
        if self.beyond821:
            self.sp2.createRoutemapOSPF(self.sps[1], self.drive_data["rtmapname"][1], map_type="ospf-out",
                                        src_proto="subshare", ospf_tag="225577", metric="39", ospf_rtype="1", action="permit")
            self.spsessions[1].execute('ospf redistribute route-map %s outbound' % self.drive_data["rtmapname"][1])
        else:
            self.ospfc = ['ospf redistribute subnet-shared', 'ospf redistribute route-type shared 1',
                          'ospf redistribute metric shared 39', 'ospf redistribute route-tag shared 225577']
            self.sp2.config_SP_OSPF(self.ospfc)

        self.step.genStep(("Verify SP1 subnet table has " + lab_credentials.get('ip_0119') + "/32 "))
        flag = self.sp1.SPRoute((lab_credentials.get('ip_0119') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0119') + "/32 in SP1 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0119') + "/32 in SP1 show subnet. == "))
            assert_equal(flag, '1')
        self.step.genStep(("Verify SP2 subnet table has " + lab_credentials.get('ip_0119') + "/32 through tunnel. "))
        flag = self.sp2.SPRoute((lab_credentials.get('ip_0119') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0119') + "/32 in SP2 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0119') + "/32 in SP2 show subnet. == "))
            assert_equal(flag, '1')

        self.step.genStep((" Verify VR2 has " + lab_credentials.get('ip_0119') + "/32 ospf route. "))
        count = 0
        while count <= 5:
            time.sleep(10)
            ret = self.cVR2.TelnetCommand('show ip ospf rib')
            print('\n')
            print(ret)
            print('\n')
            ret1 = self.vr2.parse_VR_ospf_rib(ret)
            print(ret1)
            hasit = self.vr2.ChkVR_a_route((lab_credentials.get('ip_0119') + '/32'), ret1)
            if hasit == 1:
                break
            else:
                count += 1

        if hasit == 1:
            self.step.genInfo(('== VR1 has ' + lab_credentials.get('ip_0119') + '/32 in show ip ospf rib. =='))
        else:
            self.step.genInfo(('== Not Found VR2 ' + lab_credentials.get('ip_0119') + '/32 in show ip ospf rib. =='))
            assert_equal(hasit, '1')

        self.step.genStep(("Verify VR2 route " + lab_credentials.get('ip_0119') + " metric is 40 "))
        count = flag1 = flag2 = flag3 = 0
        while count <= 6:
            time.sleep(10)
            ret = self.cVR2.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr2.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0119') + '/32'):
                    if type1[x]['Cost'] == '40':
                        self.step.genInfo((' == VR2 route ' + lab_credentials.get('ip_0119') + ' metric is 40. =='))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VR2 route ' + lab_credentials.get('ip_0119') + ' metric is NOT 40. =='))
                        self.step.genInfo((' VR2 route ' + lab_credentials.get('ip_0119') + ' metric : %s ') % type1[x]['Cost'])
                        assert_equal(type1[x]['Cost'], '40')
                    if type1[x]['Type'] == 'Ext1':
                        self.step.genInfo((' == VR2 route ' + lab_credentials.get('ip_0119') + ' type E1. == '))
                        flag2 = 1
                    else:
                        self.step.genInfo((' == VR2 route ' + lab_credentials.get('ip_0119') + ' type is NOT E1. =='))
                        assert_equal(type1[x]['Type'], 'Ext1')
                    if type1[x]['tag'] == '225577':
                        self.step.genInfo((' == VR2 route ' + lab_credentials.get('ip_0119') + ' tag 225577. == '))
                        flag3 = 1
                    else:
                        self.step.genInfo((' VR2 route ' + lab_credentials.get('ip_0119') + ' tag is NOT 225577. '))
                        assert_equal(type1[x]['tag'], '225577')

            if flag1 == 1 and flag2 == 1 and flag3 == 1:
                break
            else:
                count += 1

        self.step.genStep(("Verify VR2 route " + lab_credentials.get('ip_0120') + " metric is 40 "))
        count = flag1 = flag2 = flag3 = 0
        while count <= 0:
            time.sleep(10)
            ret = self.cVR2.TelnetCommand('show ip ospf rib')
            print(ret)
            type1 = self.vr2.parse_VR_ospf_rib(ret)
            self.step.genInfo(type1)
            num = type1['Total']
            for x in range(int(num)):
                if type1[x]['IP'] == (lab_credentials.get('ip_0120') + '/32'):
                    if type1[x]['Cost'] == '40':
                        self.step.genInfo((' == VR2 route ' + lab_credentials.get('ip_0120') + ' metric is 40. =='))
                        flag1 = 1
                    else:
                        self.step.genInfo((' == VR2 route ' + lab_credentials.get('ip_0120') + ' metric is NOT 40. =='))
                        self.step.genInfo((' VR2 route ' + lab_credentials.get('ip_0120') + ' metric : %s ') % type1[x]['Cost'])
                        assert_equal(type1[x]['Cost'], '40')
                    if type1[x]['Type'] == 'Ext1':
                        self.step.genInfo((' == VR2 route ' + lab_credentials.get('ip_0120') + ' type E1. == '))
                        flag2 = 1
                    else:
                        self.step.genInfo((' == VR2 route ' + lab_credentials.get('ip_0120') + ' type is NOT E1. =='))
                        assert_equal(type1[x]['Type'], 'Ext1')
                    if type1[x]['tag'] == '225577':
                        self.step.genInfo((' == VR2 route ' + lab_credentials.get('ip_0120') + ' tag is 225577. == '))
                        flag3 = 1
                    else:
                        self.step.genInfo((' == VR2 route ' + lab_credentials.get('ip_0120') + ' tag is NOT 225577. == '))
                        assert_equal(type1[x]['tag'], '225577')
            if flag1 == 1 and flag2 == 1 and flag3 == 1:
                break
            else:
                count += 1

    def tearDown(self):
        if self.beyond821:
            self.sp1.delRoutemap(self.spsessions[0])
            self.sp2.delRoutemap(self.spsessions[1])
        deleteTunnel(self.spsessions)
        ret = self.cVR1.TelnetList(['config t', 'no router ospf 1'])
        ret = self.cVR2.TelnetList(['config t', 'no router ospf 1'])
        self.ospfc = ['ospf redistribute metric shared 0', 'ospf redistribute route-tag shared 0',
                      'ospf redistribute route-type shared 2', 'system auto-subnet ospf-redistribute disable',
                      'no ospf interface lan0']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['ospf redistribute metric shared 0', 'ospf redistribute route-tag shared 0',
                      'ospf redistribute route-type shared 2', 'no ospf redistribute subnet-shared',
                      'no ospf interface lan0']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.cVR1.TelnetClose()
        self.cVR2.TelnetClose()
        self.spsessions[0].close()
        self.spsessions[1].close()
