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
    pytest.mark.ospfintfGP,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.test_Aconfig_change_ospf_bgp_on_same_interface
]
class TestAconfig_change_ospf_bgp_on_same_interface(TestCase):
    """
     VXOA-40199: Config bgp config on lan0, delete bgp config, config ospf on lan0, delete ospf config, make a loop for 5 times.
     author: cchao
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.step.genInfo(" TestCase: Aconfig_change_ospf_bgp_on_same_interface.py ")
        self.step.genInfo(
            " Config bgp config on lan0, delete bgp config, config ospf on lan0, delete ospf config, make a loop for 5 times.")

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

    def test_Aconfig_change_ospf_bgp_on_same_interface(self):
        for loopnum in range(5):
            self.step.genInfo(" ========================================================== ")
            self.step.genInfo(" LOOP NUMBER: %s START " % loopnum)
            self.step.genInfo(" ========================================================== ")
            self.step.genStep(" Config VR1 BGP.")
            vrc1 = ['config t', 'no router ospf 1', 'router bgp 100', 'neighbor %s remote-as 200' % self.sp1_lan0,
                    'neighbor %s soft-reconfiguration inbound' % self.sp1_lan0, 'exit', 'exit']
            for x in vrc1:
                ret = self.cVR1.TelnetCommand(x)
                print(ret)
            self.step.genStep(" Config SP1 BGP.")
            if self.beyond821:
                self.ospfc = ['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'bgp asn 200',
                              'bgp neighbor %s remote-as 100' % self.vra1_g1,
                              'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.vra1_g1,
                              'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.vra1_g1,
                              'bgp enable']
            else:
                self.ospfc = ['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'bgp asn 200',
                              'bgp neighbor %s remote-as 100 branch' % self.vra1_g1, 'bgp enable']
            self.sp1.config_SP_OSPF(self.ospfc)
            self.step.genStep(" Check SP lan0 and VR1 BGP establish. ")
            bgpup = self.sp1.ChkBGPState(self.vra1_g1)
            if bgpup == 1:
                self.step.genInfo('== SP1 lan0 bgp with VR1 is up. ==')
            else:
                self.step.genInfo('== SP1 lan0 bgp with VR1 is NOT up. ==')
                assert_equal(bgpup, '1')
            self.step.genStep(" Delete SP lan0 bgp and VR1 bgp. ")
            ret = self.cVR1.TelnetList(['config t', 'no router bgp 100', 'exit'])
            self.ospfc = ['system auto-subnet bgp-redistribute disable', 'no bgp asn 200',
                          'no bgp neighbor %s' % self.vra1_g1, 'bgp disable']
            self.sp1.config_SP_OSPF(self.ospfc)

            time.sleep(3)
            self.step.genInfo(" Sleep 3 seconds between after config/delete bgp and before config/delete ospf")

            self.step.genStep(" Config OSPF SP1 on LAN0")
            self.ospfc = ['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'ospf enable',
                          'no ospf redistribute bgp', ' no ospf redistribute local',
                          'no ospf redistribute subnet-shared', 'ospf interface lan0 area 0.0.0.0',
                          'system auto-subnet ospf-redistribute enable']
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genStep(" Config OSPF VR1")
            vrc1 = ['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum1,
                    'network %s 0.0.0.255 area 0' % self.lan0_zero, 'exit', 'exit']
            for x in vrc1:
                ret = self.cVR1.TelnetCommand(x)
                print(ret)

            self.ninfo = self.sp1.getOSPFNeighbor_Info()
            self.step.genStep("Verify SP1 LAN0, VR1 ospf is established ")
            self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr1RouterId)
            if self.isup == 'yes':
                self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr1RouterId)
            else:
                self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr1RouterId)
                assert_equal(self.isup, 'yes')

            self.step.genStep(" Delete OSPF SP1 on LAN0")
            self.ospfc = ['bgp disable', 'ospf disable', 'no ospf redistribute bgp', ' no ospf redistribute local',
                          'no ospf redistribute subnet-shared', 'no ospf interface lan0 area 0.0.0.0',
                          'system auto-subnet ospf-redistribute disable']
            self.sp1.config_SP_OSPF(self.ospfc)

            self.step.genStep(" Delete OSPF VR1")
            vrc1 = ['config t', 'no router ospf 1', 'exit']
            for x in vrc1:
                ret = self.cVR1.TelnetCommand(x)
                print(ret)

            time.sleep(3)
            self.step.genInfo(
                " Sleep 3 seconds between after config/delete ospf and before next loop config/delete bgp")

            self.step.genInfo(" ========================================================== ")
            self.step.genInfo(" LOOP NUMBER: %s END " % loopnum)
            self.step.genInfo(" ========================================================== ")

    def tearDown(self):
        deleteTunnel(self.spsessions)
        ret = self.cVR1.TelnetList(['config t', 'no router ospf 1', 'no router bgp 100', 'exit', 'exit'])
        self.ospfc = ['system auto-subnet ospf-redistribute disable', 'no ospf interface lan0',
                      'no ospf interface lan1', 'no ospf interface wan0', 'no ospf interface wan1']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system auto-subnet bgp-redistribute disable', 'no bgp asn 200',
                      'no bgp neighbor %s' % self.vra1_g1, 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.cVR1.TelnetClose()
        self.spsessions[0].close()
