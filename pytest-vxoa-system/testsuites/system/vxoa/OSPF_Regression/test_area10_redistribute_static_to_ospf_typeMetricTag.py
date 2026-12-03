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
    pytest.mark.Area10_staticRedisTo_OSPF_typeMetricTagRegTB,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.firsth,
    pytest.mark.first2
]
class Test_AREA10_Redistribute_Static_to_OSPF_typeMetricTag_RegTB(TestCase):
    """
    VXOA-45173: Redistribute static route to ospf with type, metric, tag in ospf area 10.
    author: cchao
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.step.genInfo(" TestCase: area10_redistribute_static_to_ospf_typeMetricTag.py ")
        self.step.genInfo(" OSPF AREA 10, test case is executing in SP ospf area 10. ")
        self.step.genInfo(
            (" Test redistribute static route " + lab_credentials.get('ip_0098') + " and 0.0.0.0/0 to ospf. SP1 advertise these route with configed Type, Metric, Tag. "))
        self.step.genInfo(" Config static route in SP1, SP1 redistribute the static route to ospf cisco router. ")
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

        self.vra5_g1 = self.tb_params['VR5-g1']
        print("vra5_g1 = %s " % self.vra5_g1)
        self.vra5_g2 = self.tb_params['VR5-g2']
        print("vra5_g2 = %s " % self.vra5_g2)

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
        self.wan1_first3, self.wan1_zero = self.sp1.SPNetwork(self.tb_params['ecva-wan1-ip'])
        self.vra3_g2_first3, self.vra3_g2_zero = self.sp1.SPNetwork(self.tb_params['VR3-g2'])
        print(self.vra3_g2_first3)
        print(self.vra3_g2_zero)
        self.bgp_nexthop = self.vra3_g2_first3 + '.33'
        self.sprouterid = self.lan0 + '.100'
        self.vra1_g3 = self.tb_params['VR1-g2']
        print("self.vra1_g3 = %s " % self.vra1_g3)
        self.vra2_g3 = self.tb_params['VR2-g2']
        print("self.vra2_g3 = %s " % self.vra2_g3)
        self.tga1_eth1 = self.tb_params['ospfreg-tga1']
        print("self.tga1_eth1 = %s " % self.tga1_eth1)
        self.tga2_eth1 = self.tb_params['ospfreg-tga2']
        print("self.tga2_eth1 = %s " % self.tga2_eth1)
        self.wan1_asnext = self.wan1_first3 + '.33'

        # VR1        
        testbed = unittest_globals.UnitTestGlobals.getTestbed()
        vrs = testbed.VRs()
        print("   %%%   ")
        pp = pprint.PrettyPrinter(indent=4)
        pp.pprint(vrs)
        print("   %%%   ")
        IpAddr1 = vrs[0]['mgmt_addr']
        print(" The first telnet ip: ", IpAddr1)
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

        self.vxoa_version = getApplianceVersion(self.spsessions[0], "full")
        self.version821 = self.vxoa_version.startswith('8.2.1')
        self.beyond821 = compareApplianceVersion(self.spsessions[0], "8.2.1")

    def test_AREA10static_redistributeTo_OSPF_typeMEtricTagRegTB(self):

        self.step.genStep("Config VR1 ospf area 10")
        vrc1 = ['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum1,
                ('network %s 0.0.0.255 area ' + lab_credentials.get('ip_0449')) % self.lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR1.TelnetCommand(x)
            print(ret)

        self.step.genStep("Config SP1 ospf area 10 on lan0")
        self.ospfc = ['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'ospf enable',
                      'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared',
                      ('ospf interface lan0 area ' + lab_credentials.get('ip_0449'))]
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

        self.step.genStep(("Config SP1 static route " + lab_credentials.get('ip_0098') + " and redistribute it to ospf."))
        self.ospfc = [('subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s') % self.vra2_g1,
                      ('subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s advertize enable') % self.vra2_g1,
                      ('subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s advertize-bgp disable') % self.vra2_g1,
                      ('subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s advertize-ospf enable') % self.vra2_g1,
                      ('subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s metric 50') % self.vra2_g1]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = [('subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s exclude disable') % self.vra2_g1,
                      ('subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s dir any') % self.vra2_g1]
        self.sp1.config_SP_OSPF(self.ospfc)

        # Config SP1 redistribute static route to OSPF.
        self.step.genStep(("Config SP1 redistribute " + lab_credentials.get('ip_0098') + " static route to ospf "))
        if self.beyond821:
            self.sp1.createRoutemapOSPF(self.sps[0], self.drive_data["rtmapname"][1], map_type="ospf-out",
                                        src_proto="local", action="permit")
            self.spsessions[0].execute('ospf redistribute route-map %s outbound' % self.drive_data["rtmapname"][1])
        else:
            self.ospfc = ['ospf redistribute local']
            self.sp1.config_SP_OSPF(self.ospfc)

        # Verify VR1 has route 1.5.5.5.
        self.step.genStep("Verify VR1 has route 1.5.5.5. ")
        count = 0
        while count <= 5:
            time.sleep(10)
            ret = self.cVR1.TelnetCommand('show ip route')
            print('\n')
            print(ret)
            print('\n')
            ret1 = self.vr1.parse_VR_route_table(ret)
            print(ret1)
            hasit = self.vr1.ChkVR_a_route((lab_credentials.get('ip_0098')), ret1)
            if hasit == 1:
                break
            else:
                count += 1

        if hasit == 1:
            self.step.genInfo(('== VR1 has ' + lab_credentials.get('ip_0098') + ' in show ip route. =='))
        else:
            self.step.genInfo(('== Not Found VR1 ' + lab_credentials.get('ip_0098') + ' in show ip route. =='))
            assert_equal(hasit, '1')

        self.step.genStep(("Config SP1 static route 0.0.0.0/0 and redistribute it to ospf."))
        self.ospfc = [('subnet 0.0.0.0/0 nexthop %s') % self.vra2_g1,
                      ('subnet 0.0.0.0/0 nexthop %s advertize enable') % self.vra2_g1,
                      ('subnet 0.0.0.0/0 nexthop %s advertize-bgp disable') % self.vra2_g1,
                      ('subnet 0.0.0.0/0 nexthop %s advertize-ospf enable') % self.vra2_g1,
                      ('subnet 0.0.0.0/0 nexthop %s metric 50') % self.vra2_g1]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = [('subnet 0.0.0.0/0 nexthop %s exclude disable') % self.vra2_g1,
                      ('subnet 0.0.0.0/0 nexthop %s dir any') % self.vra2_g1]
        self.sp1.config_SP_OSPF(self.ospfc)

        # Config SP1 redistribute static route to OSPF.
        self.step.genStep(("Config SP1 redistribute 0.0.0.0/0 static route to ospf with configed Type, Metric, Tag."))
        if self.beyond821:
            self.sp1.createRoutemapOSPF(self.sps[0], self.drive_data["rtmapname"][1], map_type="ospf-out",
                                        src_proto="local", ospf_tag="8111", metric="84", ospf_rtype="1",
                                        action="permit")
            self.spsessions[0].execute('ospf redistribute route-map %s outbound' % self.drive_data["rtmapname"][1])
        else:
            self.ospfc = ['ospf redistribute local', 'ospf redistribute route-type local 1',
                          'ospf redistribute metric local 84', 'ospf redistribute route-tag local 8111']
            self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep((" Verify VR1 has 0.0.0.0/0 ospf route. "))
        count = 0
        while count <= 5:
            time.sleep(10)
            ret = self.cVR1.TelnetCommand('show ip ospf rib')
            print('\n')
            print(ret)
            print('\n')
            ret1 = self.vr1.parse_VR_ospf_rib(ret)
            print(ret1)
            hasit = self.vr1.ChkVR_a_route(('0.0.0.0/0'), ret1)
            if hasit == 1:
                break
            else:
                count += 1

        if hasit == 1:
            self.step.genInfo(('== VR1 has 0.0.0.0/0 in show ip ospf rib. =='))
        else:
            self.step.genInfo(('== Not Found VR1 0.0.0.0/0 in show ip ospf rib. =='))
            assert_equal(hasit, '1')

        self.step.genStep(("Verify VR1 route " + lab_credentials.get('ip_0098') + " is E1 route "))
        ret = self.cVR1.TelnetCommand('show ip ospf rib')
        type1 = self.vr1.parse_VR_ospf_rib(ret)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0098') + '/32'):
                if type1[x]['Type'] == 'Ext1':
                    self.step.genInfo((' == VR1 route ' + lab_credentials.get('ip_0098') + ' is E1. =='))
                else:
                    self.step.genInfo((" == VR1 route " + lab_credentials.get('ip_0098') + " is NOT E1. == "))
                    assert_equal(type1[x]['Type'], 'Ext1')

        self.step.genStep(("Verify VR1 route 0.0.0.0/0 is E1 route "))
        ret = self.cVR1.TelnetCommand('show ip ospf rib')
        type1 = self.vr1.parse_VR_ospf_rib(ret)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == ('0.0.0.0/0'):
                if type1[x]['Type'] == 'Ext1':
                    self.step.genInfo((' == VR1 route 0.0.0.0/0 is E1. =='))
                else:
                    self.step.genInfo((" == VR1 route 0.0.0.0/0 is NOT E1. == "))
                    assert_equal(type1[x]['Type'], 'Ext1')

        self.step.genStep(("Verify VR1 route " + lab_credentials.get('ip_0098') + " metric is 85 "))
        ret = self.cVR1.TelnetCommand('show ip ospf rib')
        print(ret)
        type1 = self.vr1.parse_VR_ospf_rib(ret)
        self.step.genInfo(type1)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0098') + '/32'):
                if type1[x]['Cost'] == '85':
                    self.step.genInfo((' == VR1 route ' + lab_credentials.get('ip_0098') + ' metric is 85. =='))
                else:
                    self.step.genInfo((' == VR1 route ' + lab_credentials.get('ip_0098') + ' metric is NOT 85. =='))
                    self.step.genInfo((' VR1 route ' + lab_credentials.get('ip_0098') + ' metric : %s ') % type1[x]['Cost'])
                    assert_equal(type1[x]['Cost'], '85')

        self.step.genStep(("Verify VR1 route 0.0.0.0/0 metric is 85 "))
        ret = self.cVR1.TelnetCommand('show ip ospf rib')
        print(ret)
        type1 = self.vr1.parse_VR_ospf_rib(ret)
        self.step.genInfo(type1)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == ('0.0.0.0/0'):
                if type1[x]['Cost'] == '85':
                    self.step.genInfo((' == VR1 route 0.0.0.0/0 metric is 85. =='))
                else:
                    self.step.genInfo((' == VR1 route 0.0.0.0/0 metric is NOT 85. =='))
                    self.step.genInfo((' VR1 route 0.0.0.0/0 metric : %s ') % type1[x]['Cost'])
                    assert_equal(type1[x]['Cost'], '85')

        self.step.genStep(("Verify VR1 route " + lab_credentials.get('ip_0098') + " tag number is 8111. "))
        ret = self.cVR1.TelnetCommand('show ip ospf rib')
        print(ret)
        type1 = self.vr1.parse_VR_ospf_rib(ret)
        print(type1)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_0098') + '/32'):
                if type1[x]['tag'] == '8111':
                    self.step.genInfo((' == VR1 route ' + lab_credentials.get('ip_0098') + ' tag 8111. =='))
                else:
                    self.step.genInfo((' == VR1 route ' + lab_credentials.get('ip_0098') + ' tag is NOT 8111. =='))
                    assert_equal(type1[x]['tag'], '8111')

        self.step.genStep(("Verify VR1 route 0.0.0.0/0 tag number is 8111. "))
        ret = self.cVR1.TelnetCommand('show ip ospf rib')
        print(ret)
        type1 = self.vr1.parse_VR_ospf_rib(ret)
        print(type1)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == ('0.0.0.0/0'):
                if type1[x]['tag'] == '8111':
                    self.step.genInfo((' == VR1 route 0.0.0.0/0 tag 8111. =='))
                else:
                    self.step.genInfo((' == VR1 route 0.0.0.0/0 tag is NOT 8111. =='))
                    assert_equal(type1[x]['tag'], '8111')

    def tearDown(self):
        if self.beyond821:
            self.sp1.delRoutemap(self.spsessions[0])
        ret = self.cVR1.TelnetList(['config t', 'no router ospf 1'])
        self.ospfc = ['no ospf redistribute local', ('no subnet ' + lab_credentials.get('ip_0098') + '/32 nexthop %s') % self.vra2_g1,
                      ('no subnet 0.0.0.0/0 nexthop %s') % self.vra2_g1, 'no ospf interface lan0']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.cVR1.TelnetClose()
        self.spsessions[0].close()
