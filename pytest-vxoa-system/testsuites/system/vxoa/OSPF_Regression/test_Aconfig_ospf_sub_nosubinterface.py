import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from api.common.gmsrestsession import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.VmWareTools import *
from conftest import assert_equal
import pdb
import re
import pprint
import time


pytestmark = [
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.test_ospf_sub_nosubinterface
]
class TestAconfig_ospf_subintface_nosubintface(TestCase):
    """
    vxoa-40211: Verify ospf is still formed when add a sub interface under lan0, when regular lan0 and sub interface of lan0 are configed, ospf is formed well. Loop 5 times.
    author: cchao
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.step.genInfo(" TestCase: Aconfig_ospf_sub_nosubinterface.py ")
        self.step.genInfo(
            " config ospf on SP and VR, check ospf is formed, add sub interface of lan0, delete ospf config on SP, reconfig ospf config on SP, check ospf is still formed, delete rtr1 interface.")
        self.step.genInfo(
            " config sub interface on lan0, config ospf on SP and VR, check ospf is formed, delete ospf, delete rtr1.")
        self.step.genInfo(" SP has ospf disable, ospf enable, make a loop.")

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

        self.tb = GmsTestGlobals.getTestbed().name
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.lan0_ip = self.tb_params['ecva-lan0-ip']
        self.step.genInfo("self.lan0_ip = %s" % self.lan0_ip)
        self.lan1_ip = self.tb_params['ecva-lan1-ip']
        self.step.genInfo("self.lan1_ip = %s " % self.lan1_ip)
        self.sp1_wan0 = self.tb_params['ecva-wan0-ip']
        self.step.genInfo("sp1_wan0 = %s " % self.sp1_wan0)
        self.sp1_wan1 = self.tb_params['ecva-wan1-ip']
        self.step.genInfo("sp1_wan1 = %s " % self.sp1_wan1)
        self.vra1_g1 = self.tb_params['VR1-g1']
        self.step.genInfo("vra1_g1 = %s " % self.vra1_g1)

        self.lan0, self.lan0_zero = self.sp1.SPNetwork(self.tb_params['ecva-lan0-ip'])
        self.lan1, self.lan1_zero = self.sp1.SPNetwork(self.tb_params['ecva-lan1-ip'])
        self.wan0, self.wan0_zero = self.sp1.SPNetwork(self.tb_params['ecva-wan0-ip'])
        self.wan1, self.wan1_zero = self.sp1.SPNetwork(self.tb_params['ecva-wan1-ip'])
        self.sprouterid = self.lan0 + '.100'
        self.step.genInfo(" self.lan0 = %s" % self.lan0)
        self.step.genInfo(" self.lan0_zero = %s" % self.lan0_zero)
        self.step.genInfo(" self.lan1 = %s" % self.lan1)
        self.step.genInfo(" self.lan1_zero = %s" % self.lan1_zero)

        # VR1        
        testbed = unittest_globals.UnitTestGlobals.getTestbed()
        vrs = testbed.VRs()
        print("   %%%   ")
        pp = pprint.PrettyPrinter(indent=4)
        pp.pprint(vrs)
        print("   %%%   ")
        IpAddr1 = vrs[0]['mgmt_addr']
        self.step.genInfo(" The first telnet ip: %s" % IpAddr1)
        UserName1 = vrs[0]['login']
        PassWord1 = vrs[0]['password']
        Port1 = 23
        self.cVR1 = TelnetTools(IpAddr1, UserName1, PassWord1, Port1)
        self.vr1 = OSPF_VR_lib()
        self.vrnum1 = self.vr1.getVRNum(vrs[0]['name'])
        self.cVR1.TelnetOpen()
        self.cVR1.TelnetCommand('terminal length 0')
        self.vr1RouterId = '100.1.1.' + self.vrnum1
        self.step.genInfo(" self.vr1RouterId : %s" % self.vr1RouterId)

    def test_Aconfig_ospf_subintface_nosubintface(self):
        self.step.genInfo(" Config regular interface on lan0 again")
        self.ospfc = ['system router rtr1 create interface lan0 lan',
                      'system router rtr1 ip %s /24 nexthop %s vlan 0' % (self.lan0_ip, self.vra1_g1)]
        self.sp1.config_SP_OSPF(self.ospfc)

        for loopnum in range(5):
            self.ospfc = ['ospf router-id %s' % self.sprouterid, 'ospf enable']
            self.sp1.config_SP_OSPF(self.ospfc)
            self.step.genInfo(" ========================================================== ")
            self.step.genInfo(" LOOP NUMBER: %s START " % loopnum)
            self.step.genInfo(" ========================================================== ")
            # =======================================================================================
            # Config ospf on VR1 and SP1 lan0, make sure ospf is established, then add sub interface of lan0, check ospf still formed, delete ospf config, delete sub interface of lan0        
            self.step.genStep(" Config OSPF SP1")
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
            self.step.genStep("Verify SP1, VR1 ospf is established ")
            # self.isup=self.sp1.ChkOSPFNeighbor_State(self.ninfo, self.vr1RouterId)
            self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)
            if self.isup == 'yes':
                self.step.genInfo("OSPF neighbor %s, State is Up and Admin is Up" % self.vr1RouterId)
            else:
                self.step.genInfo("OSPF neighbor %s, State is NOT up" % self.vr1RouterId)
                assert_equal(self.isup, 'yes')

            self.step.genInfo(" Config subnet interface on lan0")
            self.ospfc = ['system router rtr1 ip %s /24 nexthop %s vlan 0' % (self.lan0_ip, self.vra1_g1),
                          'system router rtr1 ip %s inbound-max-bw 0' % self.lan0_ip,
                          'system router rtr1 ip %s outbound-max-bw 0' % self.lan0_ip,
                          'system router rtr1 ip %s security-mode 0' % self.lan0_ip,
                          'system router rtr1 ip %s target-in-thres 95.000000000' % self.lan0_ip,
                          'system router rtr1 ip %s target-out-thres 95.000000000' % self.lan0_ip,
                          'system router rtr1 ip %s zone 0' % self.lan0_ip]
            self.sp1.config_SP_OSPF(self.ospfc)

            time.sleep(2)
            self.step.genInfo(" Delete OSPF")
            self.ospfc = ['system auto-subnet ospf-redistribute disable', 'no ospf interface lan0']
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genStep(" Config OSPF SP1")
            self.ospfc = ['ospf interface lan0 area 0.0.0.0']
            self.sp1.config_SP_OSPF(self.ospfc)

            self.ninfo = self.sp1.getOSPFNeighbor_Info()
            self.step.genStep("Verify SP1, VR1 ospf is STILL established after added sub interface of SP1 lan0")

            self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)
            if self.isup == 'yes':
                self.step.genInfo("OSPF neighbor %s, State is Up and Admin is Up" % self.vr1RouterId)
            else:
                self.step.genInfo("OSPF neighbor %s, State is NOT up" % self.vr1RouterId)
                assert_equal(self.isup, 'yes')

            self.step.genInfo(" Delete rtr1 interface on lan0")
            self.ospfc = ['no system router rtr1']
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genInfo(" Config regular interface on lan0")
            self.ospfc = ['system router rtr1 create interface lan0 lan',
                          'system router rtr1 ip %s /24 nexthop %s vlan 0' % (self.lan0_ip, self.vra1_g1)]
            self.sp1.config_SP_OSPF(self.ospfc)

            # =========================================================================================
            # Config SP1 regular lan0 and sub interface on lan0, config OSPF on both sides, check ospf formed, delete ospf config without ospf disable ospf enable, delete sub interface of lan0
            self.step.genInfo(" Config regular interface on lan0")
            self.ospfc = ['system router rtr1 create interface lan0 lan',
                          'system router rtr1 ip %s /24 nexthop %s vlan 0' % (self.lan0_ip, self.vra1_g1)]
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genInfo(" Config sub interface on lan0")
            self.ospfc = ['system router rtr1 ip %s /24 nexthop %s vlan 0' % (self.lan0_ip, self.vra1_g1),
                          'system router rtr1 ip %s inbound-max-bw 0' % self.lan0_ip,
                          'system router rtr1 ip %s outbound-max-bw 0' % self.lan0_ip,
                          'system router rtr1 ip %s security-mode 0' % self.lan0_ip,
                          'system router rtr1 ip %s target-in-thres 95.000000000' % self.lan0_ip,
                          'system router rtr1 ip %s target-out-thres 95.000000000' % self.lan0_ip,
                          'system router rtr1 ip %s zone 0' % self.lan0_ip]
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genStep(" Config OSPF SP1")
            self.ospfc = ['ospf interface lan0 area 0.0.0.0']
            self.sp1.config_SP_OSPF(self.ospfc)

            self.ninfo = self.sp1.getOSPFNeighbor_Info()
            self.step.genStep("Verify SP1, VR1 ospf is established ")

            self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)
            if self.isup == 'yes':
                self.step.genInfo("OSPF neighbor %s, State is Up and Admin is Up" % self.vr1RouterId)
            else:
                self.step.genInfo("OSPF neighbor %s, State is NOT up" % self.vr1RouterId)
                assert_equal(self.isup, 'yes')

            self.step.genInfo(" Delete OSPF")
            self.ospfc = ['system auto-subnet ospf-redistribute disable', 'no ospf interface lan0']
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genInfo(" Delete rtr1 interface on lan0")
            self.ospfc = ['no system router rtr1']
            self.sp1.config_SP_OSPF(self.ospfc)

            time.sleep(5)
            self.step.genInfo(" Config regular interface on lan0 again")
            self.ospfc = ['system router rtr1 create interface lan0 lan',
                          'system router rtr1 ip %s /24 nexthop %s vlan 0' % (self.lan0_ip, self.vra1_g1)]
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genInfo(" ========================================================== ")
            self.step.genInfo(" LOOP NUMBER: %s END " % loopnum)
            self.step.genInfo(" ========================================================== ")

    def tearDown(self):
        ret = self.cVR1.TelnetList(['config t', 'no router ospf 1'])
        self.ospfc = ['no ospf interface lan0']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.cVR1.TelnetClose()
        self.spsessions[0].close()
