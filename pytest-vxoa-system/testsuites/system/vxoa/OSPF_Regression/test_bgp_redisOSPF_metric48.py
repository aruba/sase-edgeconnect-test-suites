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
    pytest.mark.test_bgp_redisOSPF_metric48RegTB,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.secondh,
    pytest.mark.OSPFsecondh
]
class TestBGP_RedistributeTo_ospf_with_Metric48_RegTB(TestCase):
    """
    VXOA-40208: Verify SP1 has ospf neighbor and bgp neighbor, SP1 redistribute bgp routes to ospf neighbor with configed metric 48.
    author: cchao
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.step.genInfo(" TestCase: test_bgp_redisOSPF_metric48.py ")
        self.step.genInfo(
            " Test bgp route redistribute to ospf to SP1 and SP1 redistribute out this route config metric 48. ")
        self.step.genInfo(" Check cisco router is receiving this route metric 48. ")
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

        self.ospfreg_tga1 = self.tb_params['ospfreg-tga1']
        print("ospfreg_tga1 = %s " % self.ospfreg_tga1)
        self.ospfreg_tga2 = self.tb_params['ospfreg-tga2']
        print("ospfreg_tga2 = %s " % self.ospfreg_tga2)
        self.ospfreg_tgb1 = self.tb_params['ospfreg-tgb1']
        print("ospfreg_tgb1 = %s " % self.ospfreg_tgb1)
        self.ospfreg_tgb2 = self.tb_params['ospfreg-tgb2']
        print("ospfreg_tgb2 = %s " % self.ospfreg_tgb2)

        self.lan0, self.lan0_zero = self.sp1.SPNetwork(self.tb_params['ecva-lan0-ip'])
        self.lan1, self.lan1_zero = self.sp1.SPNetwork(self.tb_params['ecva-lan1-ip'])
        self.wan0, self.wan0_zero = self.sp1.SPNetwork(self.tb_params['ecva-wan0-ip'])
        self.wan1, self.wan1_zero = self.sp1.SPNetwork(self.tb_params['ecva-wan1-ip'])
        self.sprouterid = self.lan0 + '.100'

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
        self.step.genInfo(" The VR1 telnet ip: %s " % IpAddr1)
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
        self.step.genInfo(" The VR2 ip: %s" % IpAddr2)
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
        self.step.genInfo(" The VR3 ip: %s" % IpAddr3)
        self.step.genInfo(" The VR3 telnet ip: %s " % IpAddr3)
        self.cVR3 = TelnetTools(IpAddr3, UserName3, PassWord3, Port3)
        self.vr3 = OSPF_VR_lib()
        self.vrnum3 = self.vr3.getVRNum(vrs[4]['name'])
        self.cVR3.TelnetOpen()
        self.cVR3.TelnetCommand('terminal length 0')
        self.vr3RouterId = '100.1.1.' + self.vrnum3
        self.vra5_g1_three, self.vra5_g1_zero = self.sp1.SPNetwork(self.tb_params['VR5-g1'])
        self.bgp_nexthop = self.vra5_g1_three + '.30'

        self.vxoa_version = getApplianceVersion(self.spsessions[0], "full")
        self.version821 = self.vxoa_version.startswith('8.2.1')
        self.beyond821 = compareApplianceVersion(self.spsessions[0], "8.2.1")

    def test_bgp_redistributeto_ospf_Metric48_RegTB(self):
        out1 = self.sp1.showVersion()
        self.step.genInfo(" SP1 show version ")
        self.step.genInfo(out1)
        self.step.genStep("Config VR1 ospf area 0")
        vrc1 = ['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum1,
                ('network %s 0.0.0.255 area 0') % self.lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR1.TelnetCommand(x)
            print(ret)

        self.step.genStep("Config VR3 BGP")
        vrc3 = ['config t', 'no router ospf 1', 'router bgp 100', 'neighbor %s remote-as 200' % self.sp1_wan0,
                'neighbor %s soft-reconfiguration inbound' % self.sp1_wan0, 'exit', 'exit']
        for x in vrc3:
            ret = self.cVR3.TelnetCommand(x)
            print(ret)

        self.step.genStep("Config SP1 ospf area 0 on lan0, BGP on wan0")
        self.ospfc = ['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'ospf enable',
                      'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared',
                      ('ospf interface lan0 area 0.0.0.0')]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ninfo = self.sp1.getOSPFNeighbor_Info()
        self.step.genStep("Verify SP1, VR1 ospf is established ")
        # self.isup=self.sp1.ChkOSPFNeighbor_State(self.ninfo, self.vr1RouterId)
        self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr1RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr1RouterId)
            assert_equal(self.isup, 'yes')

            # Verify SP1, VR3 BGP is established
        self.step.genStep("Verify SP1, VR3 BGP is established ")
        if self.beyond821:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp asn 200', 'bgp router-id %s' % self.sprouterid, 'ospf enable',
                          'bgp neighbor %s remote-as 100' % self.vra5_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_pe inbound' % self.vra5_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_pe outbound' % self.vra5_g2,
                          'bgp enable']
            self.sp1.config_SP_OSPF(self.ospfc)
        else:
            self.ospfc = ['bgp disable', 'bgp asn 200', 'bgp neighbor %s remote-as 100 pe-router' % self.vra5_g2,
                          'bgp enable']
            self.sp1.config_SP_OSPF(self.ospfc)
        bgpup = self.sp1.ChkBGPState(self.vra5_g2)
        if bgpup == 1:
            self.step.genInfo('== SP1 bgp with VR3 is up. ==')
        else:
            self.step.genInfo('== SP1 bgp with VR3 is NOT up. ==')
            self.spsessions[0] = self.__rebootSP(self.spsessions[0])
            out2 = self.spsessions[0].execute('show version')
            self.step.genInfo(out2)
            self.sp1 = OSPF_SP_lib(self.spsessions[0], self.sps)
            bgpup = self.sp1.ChkBGPState(self.vra5_g2)
            if bgpup == 1:
                self.step.genInfo(' == SP1 bgp with VR3 is UP.')
            else:
                self.step.genInfo('== SP1 bgp with VR3 is NOT up. ==')
                assert_equal(bgpup, '1')

        # Config SP1 redistribute bgp route to OSPF.
        self.step.genStep("Config SP1 redistribute bgp route to ospf ")
        if self.beyond821:
            self.sp1.createRoutemapOSPF(self.sps[0], self.drive_data["rtmapname"][1], map_type="ospf-out",
                                        src_proto="bgp", metric="47", action="permit")
            self.spsessions[0].execute('ospf redistribute route-map %s outbound' % self.drive_data["rtmapname"][1])
        else:
            self.ospfc = ['ospf redistribute bgp', 'ospf redistribute metric bgp 48']
            self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep((" Configed " + lab_credentials.get('ip_0117') + "/32 static route and redistribute to BGP in VR3. "))
        vrc3 = ['config t', ('ip route ' + lab_credentials.get('ip_0117') + ' 255.255.255.255 %s ') % self.bgp_nexthop]
        for x in vrc3:
            ret = self.cVR3.TelnetCommand(x)
            print(ret)
        vrc3 = ['router bgp 100', 'redistribute static', 'exit', 'exit']
        for x in vrc3:
            ret = self.cVR3.TelnetCommand(x)
            print(ret)

            # Verify VR1 has route 2.1.1.1.
        self.step.genStep("Verify VR1 has route 2.1.1.1. ")
        count = 0
        while count <= 5:
            time.sleep(10)
            ret = self.cVR1.TelnetCommand('show ip route')
            print('\n')
            print(ret)
            print('\n')
            ret1 = self.vr1.parse_VR_route_table(ret)
            print(ret1)
            hasit = self.vr1.ChkVR_a_route((lab_credentials.get('ip_0117')), ret1)
            if hasit == 1:
                break
            else:
                count += 1

        if hasit == 1:
            self.step.genInfo(('== VR1 has ' + lab_credentials.get('ip_0117') + ' in show ip route. =='))
        else:
            self.step.genInfo(('== Not Found VR1 ' + lab_credentials.get('ip_0117') + ' in show ip route. =='))
            assert_equal(hasit, '1')

        self.step.genStep(("Verify VR1 route " + lab_credentials.get('ip_0117') + " metric is 48 "))
        ret = self.cVR1.TelnetCommand('show ip route')
        print(ret)
        type1 = self.vr1.parse_VR_route_table(ret)
        print(type1)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0117')):
                num1 = type1[x]['metric']
                m = re.search(r'\/(\d+)', num1)
                if m != None:
                    print(m.group(1))
                    if m.group(1) == '48':
                        self.step.genInfo((' == VR1 route ' + lab_credentials.get('ip_0117') + ' metric is 48. =='))
                    else:
                        self.step.genInfo((' == VR1 route ' + lab_credentials.get('ip_0117') + ' metric is NOT 48. =='))
                        self.step.genInfo((' VR1 ' + lab_credentials.get('ip_0117') + ' metric : %s ') % m.group(1))
                        assert_equal(m.group(1), '48')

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
        ret = self.cVR1.TelnetList(['config t', 'no router ospf 1'])
        ret = self.cVR3.TelnetList(['config t', 'no router bgp 100'])
        self.ospfc = ['ospf redistribute route-type bgp 2', 'ospf redistribute metric bgp 0',
                      'ospf redistribute route-tag bgp 0', 'no ospf interface lan0', 'ospf disable',
                      'no ospf redistribute bgp', 'no bgp neighbor %s' % self.vra5_g2]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.spc = ['no bgp neighbor %s' % self.vra5_g2, 'no bgp asn 200', 'bgp disable', ]
        self.sp1.config_SP_OSPF(self.spc)
        self.cVR1.TelnetClose()
        self.cVR2.TelnetClose()
        self.cVR3.TelnetClose()
        self.spsessions[0].close()
