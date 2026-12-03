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
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.test_change_ospf_interface
]
class TestAconfig_change_ospf_interface(TestCase):
    """
     VXOA-40233: Keep changing ospf configuration on lan0, lan1, wan0, wan1. Make a loop 5 times.
     author: cchao
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.step.genInfo(" TestCase: Aconfig_change_ospf_interface.py ")
        self.step.genInfo(
            " Config ospf on lan0, delete it, config ospf on lan1, delete it, config ospf on wan0, delete it, config ospf on wan1, delete it.")
        self.step.genInfo(" make a loop for 5 times.")

        # ECV
        self.sp_name = ['ECVA']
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
        self.vra3_g1 = self.tb_params['VR5-g2']
        print("vra3_g1 = %s " % self.vra3_g1)
        self.vra4_g1 = self.tb_params['VR6-g2']
        print("vra4_g1 = %s " % self.vra4_g1)
        self.lan0, self.lan0_zero = self.sp1.SPNetwork(self.tb_params['ecva-lan0-ip'])
        self.lan1, self.lan1_zero = self.sp1.SPNetwork(self.tb_params['ecva-lan1-ip'])
        self.wan0, self.wan0_zero = self.sp1.SPNetwork(self.tb_params['ecva-wan0-ip'])
        self.wan1, self.wan1_zero = self.sp1.SPNetwork(self.tb_params['ecva-wan1-ip'])
        self.sprouterid = self.lan0 + '.100'

        # VR1        
        testbed = unittest_globals.UnitTestGlobals.getTestbed()
        vrs = testbed.VRs()
        print("   %%%   ")
        pp = pprint.PrettyPrinter(indent=8)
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

        # VR5
        # pdb.set_trace()
        IpAddr3 = vrs[4]['mgmt_addr']
        UserName3 = vrs[4]['login']
        PassWord3 = vrs[4]['password']
        Port3 = 23
        self.cVR3 = TelnetTools(IpAddr3, UserName3, PassWord3, Port3)
        self.vr3 = OSPF_VR_lib()
        self.vrnum3 = self.vr3.getVRNum(vrs[4]['name'])
        self.cVR3.TelnetOpen()
        self.cVR3.TelnetCommand('terminal length 0')
        self.vr3RouterId = '100.1.1.' + self.vrnum3

        # VR6
        # pdb.set_trace()
        IpAddr4 = vrs[5]['mgmt_addr']
        UserName4 = vrs[5]['login']
        PassWord4 = vrs[5]['password']
        Port4 = 23
        self.cVR4 = TelnetTools(IpAddr4, UserName4, PassWord4, Port4)
        self.vr4 = OSPF_VR_lib()
        self.vrnum4 = self.vr4.getVRNum(vrs[5]['name'])
        self.cVR4.TelnetOpen()
        self.cVR4.TelnetCommand('terminal length 0')
        self.vr4RouterId = '100.1.1.' + self.vrnum4

    def test_Aconfig_change_ospf_interface(self):
        for loopnum in range(5):
            self.ospfc = ['ospf enable', 'bgp enable']
            self.sp1.config_SP_OSPF(self.ospfc)
            self.step.genInfo(" ========================================================== ")
            self.step.genInfo(" LOOP NUMBER: %s START " % loopnum)
            self.step.genInfo(" ========================================================== ")
            self.step.genStep(" Config OSPF SP1 on LAN0")
            # self.ospfc=['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'ospf enable', 'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared', 'ospf interface lan0 area 0.0.0.0', 'system auto-subnet ospf-redistribute enable']
            self.ospfc = ['ospf interface lan0 area 0.0.0.0']
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genStep(" Config OSPF VR1")
            vrc1 = ['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum1,
                    'network %s 0.0.0.255 area 0' % self.lan0_zero, 'exit', 'exit']
            for x in vrc1:
                ret = self.cVR1.TelnetCommand(x)
                print(ret)

            self.ninfo = self.sp1.getOSPFNeighbor_Info()
            self.step.genStep("Verify SP1 LAN0, VR1 ospf is established ")
            # self.isup=self.sp1.ChkOSPFNeighbor_State_Loop(self.ninfo, self.vr1RouterId)
            self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)
            if self.isup == 'yes':
                self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr1RouterId)
            else:
                self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr1RouterId)
                assert_equal(self.isup, 'yes')

            self.step.genStep(" Delete ospf on SP1 LAN0")
            self.ospfc = ['no ospf interface lan0']
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genStep("Verify SP1 LAN0, VR1 ospf is NOT established ")
            ans = self.sp1.no_ospf_neighbor()
            self.step.genInfo('VALUE ans: %s' % ans)
            if ans == 0:
                self.step.genStep("OSPF neighbor %s, State is NOT Up " % self.vr1RouterId)
            else:
                self.step.genStep("OSPF neighbor %s, State is up" % self.vr1RouterId)
                assert_equal(ans, 0)

                # config ospf on SP1 LAN1
            self.step.genStep(" Config OSPF SP1 on LAN1")
            # self.ospfc=['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'ospf enable', 'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared', 'ospf interface lan1 area 0.0.0.0', 'system auto-subnet ospf-redistribute enable']
            self.ospfc = ['ospf interface lan1 area 0.0.0.0']
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genStep(" Config OSPF VR2")
            vrc2 = ['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum2,
                    'network %s 0.0.0.255 area 0' % self.lan1_zero, 'exit', 'exit']
            for x in vrc2:
                ret = self.cVR2.TelnetCommand(x)
                print(ret)

            self.ninfo = self.sp1.getOSPFNeighbor_Info()
            self.step.genStep("Verify SP1 LAN1, VR2 ospf is established ")
            # self.isup=self.sp1.ChkOSPFNeighbor_State(self.ninfo, self.vr2RouterId)
            self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr2RouterId)
            if self.isup == 'yes':
                self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr2RouterId)
            else:
                self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr2RouterId)
                assert_equal(self.isup, 'yes')

            self.step.genStep(" Delete ospf on SP1 LAN1")
            self.ospfc = ['no ospf interface lan1']
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genStep("Verify SP1 LAN1, VR2 ospf is NOT established ")
            ans = self.sp1.no_ospf_neighbor()
            self.step.genInfo('VALUE ans: %s' % ans)
            if ans == 0:
                self.step.genStep("OSPF neighbor %s, State is NOT Up " % self.vr2RouterId)
            else:
                self.step.genStep("OSPF neighbor %s, State is up" % self.vr2RouterId)
                assert_equal(ans, 0)

                # config ospf on SP1 WAN0
            self.step.genStep(" Config OSPF SP1 on WAN0")
            # self.ospfc=['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'ospf enable', 'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared', 'ospf interface wan0 area 0.0.0.0', 'system auto-subnet ospf-redistribute enable']
            self.ospfc = ['ospf interface wan0 area 0.0.0.0']
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genStep(" Config OSPF VR5")
            vrc3 = ['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum3,
                    'network %s 0.0.0.255 area 0' % self.wan0_zero, 'exit', 'exit']
            for x in vrc3:
                ret = self.cVR3.TelnetCommand(x)
                print(ret)

            self.ninfo = self.sp1.getOSPFNeighbor_Info()
            self.step.genStep("Verify SP1 WAN0, VR5 ospf is established ")
            # self.isup=self.sp1.ChkOSPFNeighbor_State(self.ninfo, self.vr1RouterId)
            self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr3RouterId)
            if self.isup == 'yes':
                self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr3RouterId)
            else:
                self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr3RouterId)
                assert_equal(self.isup, 'yes')

            self.step.genStep(" Delete ospf on SP1 WAN0")
            self.ospfc = ['no ospf interface wan0']
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genStep("Verify SP1 WAN0, VR5 ospf is NOT established ")
            ans = self.sp1.no_ospf_neighbor()
            self.step.genInfo('VALUE ans: %s' % ans)
            if ans == 0:
                self.step.genStep("OSPF neighbor %s, State is NOT Up " % self.vr3RouterId)
            else:
                self.step.genStep("OSPF neighbor %s, State is up" % self.vr3RouterId)
                assert_equal(ans, 0)

                # config ospf on SP1 WAN1
            self.step.genStep(" Config OSPF SP1 on WAN1")
            # self.ospfc=['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'ospf enable', 'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared', 'ospf interface wan1 area 0.0.0.0', 'system auto-subnet ospf-redistribute enable']
            self.ospfc = ['ospf interface wan1 area 0.0.0.0']
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genStep(" Config OSPF VR6")
            vrc4 = ['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum4,
                    'network %s 0.0.0.255 area 0' % self.wan1_zero, 'exit', 'exit']
            for x in vrc4:
                ret = self.cVR4.TelnetCommand(x)
                print(ret)

            self.ninfo = self.sp1.getOSPFNeighbor_Info()
            self.step.genStep("Verify SP1 WAN1, VR6 ospf is established ")
            # self.isup=self.sp1.ChkOSPFNeighbor_State(self.ninfo, self.vr4RouterId)
            self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr4RouterId)
            if self.isup == 'yes':
                self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr4RouterId)
            else:
                self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr4RouterId)
                assert_equal(self.isup, 'yes')

            self.step.genStep(" Delete ospf on SP1 WAN1")
            self.ospfc = ['no ospf interface wan1']
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genStep("Verify SP1 WAN1, VR6 ospf is NOT established ")
            ans = self.sp1.no_ospf_neighbor()
            self.step.genInfo('VALUE ans: %s' % ans)
            if ans == 0:
                self.step.genStep("OSPF neighbor %s, State is NOT Up " % self.vr4RouterId)
            else:
                self.step.genStep("OSPF neighbor %s, State is up" % self.vr4RouterId)
                assert_equal(ans, 0)
            self.step.genInfo(" ========================================================== ")
            self.step.genInfo(" LOOP NUMBER: %s END " % loopnum)
            self.step.genInfo(" ========================================================== ")

    def tearDown(self):

        deleteTunnel(self.spsessions)
        ret = self.cVR1.TelnetList(['config t', 'no router ospf 1', 'exit', 'exit'])
        ret = self.cVR2.TelnetList(['config t', 'no router ospf 1', 'exit', 'exit'])
        ret = self.cVR3.TelnetList(['config t', 'no router ospf 1', 'exit', 'exit'])
        ret = self.cVR4.TelnetList(['config t', 'no router ospf 1', 'exit', 'exit'])

        self.ospfc = ['system auto-subnet ospf-redistribute disable', 'no ospf interface lan0',
                      'no ospf interface lan1', 'no ospf interface wan0', 'no ospf interface wan1']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.cVR1.TelnetClose()
        self.cVR2.TelnetClose()
        self.cVR3.TelnetClose()
        self.cVR4.TelnetClose()
        self.spsessions[0].close()
        # self.spsessions[1].close()
