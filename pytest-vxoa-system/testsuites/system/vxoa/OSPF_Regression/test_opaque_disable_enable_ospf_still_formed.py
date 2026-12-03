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
    pytest.mark.opaque3_regression,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.opaqueOne
]
class Test_Ospf_opaque_disable_enable_CheckCLI(TestCase):

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.step.genInfo(" TestCase: ospf_area0_area2_Route.py ")
        self.step.genInfo(" VR1 has loopback joins ospf area 2, SP1 lears this area 2 ospf route.")
        self.step.genInfo(
            (" VR1 loopback 1 ip " + lab_credentials.get('ip_0119') + "/32 joins ospf area 0, VR1 loopback 2 ip " + lab_credentials.get('ip_0120') + "/32 joins ospf area 2."))
        self.step.genInfo(" Check SP1 has this area 2 ospf route.")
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
        self.vra2_g1 = self.tb_params['VR2-g1']
        print("vra2_g1 = %s " % self.vra2_g1)
        self.vra3_g1 = self.tb_params['VR5-g1']
        print("vra3_g1 = %s " % self.vra3_g1)
        self.vra4_g1 = self.tb_params['VR6-g1']
        print("vra4_g1 = %s " % self.vra4_g1)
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
        self.vrc1_g1 = self.tb_params['VR3-g1']
        print("vrc1_g1 = %s " % self.vrc1_g1)
        self.vrc1_g2 = self.tb_params['VR3-g2']
        print("vrc1_g2 = %s " % self.vrc1_g2)
        self.vrc1_g3 = self.tb_params['VR3-g3']
        print("vrc1_g3 = %s " % self.vrc1_g3)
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

    def test_ospf_opaque_disable_enable_checkCLI(self):
        flag1 = flag2 = 0
        self.step.genStep(" Disable ospf opaque in SP1. ")
        self.ospfc = ['ospf enable', 'ospf opaque disable']
        self.sp1.config_SP_OSPF(self.ospfc)
        for x in range(10):
            time.sleep(5)
            v1 = self.sp1.show_ospf_summary()
            self.step.genInfo(v1)
            if v1 == 'false':
                flag1 = 1
                self.step.genInfo(" OSPF opaque is disabled. ")
                break
        if flag1 == 0:
            self.step.genInfo(" OSPF opaque is not disabled. ")
            assert_equal(v1, 'false')

        self.step.genStep("Config VR1 ospf area 0")
        vrc1 = ['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum1,
                ('network %s 0.0.0.255 area 0.0.0.0') % self.lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR1.TelnetCommand(x)
            print(ret)

        self.step.genStep(" Config OSPF in SP1 when OSPF opaque is disabled. ")
        self.ospfc = ['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'ospf enable',
                      'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared',
                      ('ospf interface lan0 area 0.0.0.0')]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr1RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr1RouterId)
            assert_equal(self.isup, 'yes')

        time.sleep(20)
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

        flag2 = 0
        self.step.genStep(" Enable ospf opaque in SP1. ")
        self.ospfc = ['ospf opaque enable']
        self.sp1.config_SP_OSPF(self.ospfc)
        for x in range(10):
            time.sleep(5)
            v1 = self.sp1.show_ospf_summary()
            self.step.genInfo(v1)
            if v1 == 'true':
                flag2 = 1
                self.step.genInfo(" OSPF opaque is enabled. ")
                break

        if flag2 == 0:
            self.step.genInfo(" OSPF opaque is not enabled. ")
            assert_equal(v1, 'true')

        self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr1RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr1RouterId)
            assert_equal(self.isup, 'yes')

        time.sleep(20)
        self.step.genStep(("Verify SP1 subnet table has " + lab_credentials.get('ip_0044') + "/32. "))
        flag = self.sp1.SPRoute((lab_credentials.get('ip_0044') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0044') + " in SP1 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0044') + " in SP1 show subnet. == "))
            assert_equal(flag, '1')

    def tearDown(self):
        deleteTunnel(self.spsessions)
        ret = self.cVR1.TelnetList(['config t', 'no router ospf 1'])
        self.ospfc = ['system auto-subnet ospf-redistribute disable', 'no ospf interface lan0', 'ospf opaque enable']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.cVR1.TelnetClose()
        self.spsessions[0].close()
        self.spsessions[1].close()
