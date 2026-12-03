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
    pytest.mark.ospfTFilter,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common,
    pytest.mark.secondh,
    pytest.mark.ospf_tunnelGP,
    pytest.mark.OSPFsecondh
]
class TestOspf_Tunnel_filterOut_RegTestBed(TestCase):
    """
    VXOA-45616: Verify ospf filter is working properly.
    author: cchao
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.step.genInfo(" TestCase: ospf_tunnel_filterOut.py ")
        self.step.genInfo(
            (" SP1 learns " + lab_credentials.get('ip_0044') + " with tag number 1231, configed filter out tag 1231 means will not redistribute any route with tag 1231, SP2 will not learn " + lab_credentials.get('ip_0044') + " through tunnel. "))
        self.step.genInfo(
            (" SP1 learns " + lab_credentials.get('ip_0046') + " with tag 9900, SP2 will learn " + lab_credentials.get('ip_0046') + " with tag 3322 because it is not filtering out. "))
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
        self.vxoa_version = getApplianceVersion(self.spsessions[0], "full")
        self.version821 = self.vxoa_version.startswith('8.2.1')
        self.beyond821 = compareApplianceVersion(self.spsessions[0], "8.2.1")

    def test_ospf_tunnel_filterOutRegTB(self):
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

        self.step.genStep(" Config VR1 ospf with SP1. ")
        vrc1 = ['config t', 'no router ospf 1', 'router ospf 1', 'router-id 100.1.1.%s' % self.vrnum1,
                ('network %s 0.0.0.255 area 0') % self.lan0_zero, 'exit', 'exit']
        for x in vrc1:
            ret = self.cVR1.TelnetCommand(x)
            print(ret)
        self.step.genStep("Config SP1 ospf area 0 and enable subnet share ospf routes.")
        self.ospfc = ['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sprouterid, 'ospf enable',
                      'no ospf redistribute bgp', ' no ospf redistribute local', 'no ospf redistribute subnet-shared',
                      ('ospf interface lan0 area 0.0.0.0'), 'system auto-subnet ospf-redistribute enable']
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

        if self.beyond821:
            self.step.genStep(" Config SP redistribute ospf,bgp routes to peer.")
            self.sp1.createRoutemapSub(self.sps[0], self.drive_data["rtmapname"][0], map_type="subshare-out",
                                       action="permit")
            self.sp2.createRoutemapSub(self.sps[1], self.drive_data["rtmapname"][0], map_type="subshare-out",
                                       action="permit")
            self.spsessions[0].execute('system auto-subnet route-map %s outbound' % self.drive_data["rtmapname"][0])
            self.spsessions[1].execute('system auto-subnet route-map %s outbound' % self.drive_data["rtmapname"][0])

        self.step.genStep("Config SP1 ospf filter 1231. So route with tag 1231 will NOT redistribute through tunnel. ")
        if self.beyond821:
            self.sp1.addRoutemap(self.sps[0], self.drive_data["rtmapname"][0], map_type="subshare-out", prio="10", src_proto="ospf", match_ospf_tag="1231", action="deny")
            self.spsessions[0].execute('ospf redistribute route-map %s outbound' % self.drive_data["rtmapname"][1])
        else:
            self.ospfc = ['system auto-subnet ospf-redistribute filter 1231',
                          'system auto-subnet ospf-redistribute metric 0']
            self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(
            (" VR1 Config " + lab_credentials.get('ip_0044') + " tag 1231 route and " + lab_credentials.get('ip_0045') + " no tag route in VR1, config " + lab_credentials.get('ip_0046') + " tag 9900 "))
        vrc1 = ['config t', ('ip route ' + lab_credentials.get('ip_0044') + ' 255.255.255.255 %s tag 1231') % self.tga1_eth1,
                ('ip route ' + lab_credentials.get('ip_0045') + ' 255.255.255.255 %s') % self.tga1_eth1,
                ('ip route ' + lab_credentials.get('ip_0046') + ' 255.255.255.255 %s tag 9900') % self.tga1_eth1, 'router ospf 1', 'redistribute static',
                'exit', 'exit']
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

        self.step.genStep(("Verify SP2 subnet table has NO " + lab_credentials.get('ip_0044') + "/32 through tunnel. "))
        self.SP2_Not_have_particularRoute((lab_credentials.get('ip_0044') + "/32"))

        self.step.genStep(("Verify SP1 subnet table has " + lab_credentials.get('ip_0045') + "/32. "))
        flag = self.sp1.SPRoute((lab_credentials.get('ip_0045') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0045') + " in SP1 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0045') + " in SP1 show subnet. == "))
            assert_equal(flag, '1')
        self.step.genStep(("Verify SP2 subnet table has " + lab_credentials.get('ip_0045') + "/32 through tunnel. "))
        flag = self.sp2.SPRoute((lab_credentials.get('ip_0045') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0045') + " in SP2 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0045') + " in SP2 show subnet. == "))
            assert_equal(flag, '1')

        self.step.genStep(("Verify SP1 subnet table has " + lab_credentials.get('ip_0046') + "/32. "))
        flag = self.sp1.SPRoute((lab_credentials.get('ip_0046') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0046') + " in SP1 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0046') + " in SP1 show subnet. == "))
            assert_equal(flag, '1')
        self.step.genStep(("Verify SP2 subnet table has " + lab_credentials.get('ip_0046') + "/32 through tunnel. "))
        flag = self.sp2.SPRoute((lab_credentials.get('ip_0046') + '/32'))
        if flag == 1:
            self.step.genInfo((" == Found " + lab_credentials.get('ip_0046') + " in SP2 show subnet. == "))
        else:
            self.step.genInfo((" == NOT Found " + lab_credentials.get('ip_0046') + " in SP2 show subnet. == "))
            assert_equal(flag, '1')

    def SP2_Not_have_particularRoute(self, ipaddress):
        found = 0
        self.step.genStep(" Check destination route %s is not in SP2 route table" % ipaddress)
        for x in range(12):
            self.step.genInfo(" ======================================================= ")
            # self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp2.Show_Subnet_Dump(ipaddress)
            self.step.genInfo(flag1)
            if flag1 == 0:
                self.step.genInfo(" Not find %s in SP2 subnet route table " % ipaddress)
                found = 1
                break
            else:
                self.step.genInfo(" Still found %s in SP2 subnet route table " % ipaddress)
        if found == 0:
            self.step.genInfo(" Still found %s in SP2 subnet route table " % ipaddress)
            raise AssertionError(" == Still found %s in SP2 subnet route table " % ipaddress)

    def tearDown(self):
        if self.beyond821:
            self.sp1.delRoutemap(self.spsessions[0])
            self.sp2.delRoutemap(self.spsessions[1])
        deleteTunnel(self.spsessions)
        ret = self.cVR1.TelnetList(['config t', 'no router ospf 1'])
        self.ospfc = ['system auto-subnet ospf-redistribute filter 0', 'system auto-subnet ospf-redistribute disable',
                      'no ospf interface lan0']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.cVR1.TelnetClose()
        self.spsessions[0].close()
        self.spsessions[1].close()
