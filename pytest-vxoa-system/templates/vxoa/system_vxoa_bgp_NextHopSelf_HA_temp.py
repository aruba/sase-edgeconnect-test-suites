# coding=utf-8
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.system_mega_tun_helpers import *
from testsuites.system.common.system_helpers import *
from testsuites.system.common.Flowlib import *
from conftest import assert_equal
import time
import pdb


class SystemVxoaBGPNextHopSelf_HA(unittest.TestCase):
    """
    Testbed is AdminDistanceBGPGracefulRestart
    Steps of this template:
    1) 
    2) 
    3) teardown
    author: cchao
    """

    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        # self.sp_name = ['cchao-ecva2', 'cchao-ecva']
        self.sp_name = ['ecva', 'ecva2']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
            # self.step.genInfo( " *** *** *** ")
            self.step.genInfo("%s" % self.sps[0])
            self.step.genInfo(" *** *** *** ")
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.sp1 = OSPF_SP_lib(self.spsessions[0], self.sps)
        self.sp2 = OSPF_SP_lib(self.spsessions[1], self.sps)

        self.gmsrest = GmsRest()

        self.flowHelp = FlowsHelpers()

        self.flowthings = Flowlib()

        # self.tgs_name = ['tga1', 'tgb1']
        # self.tgs = createSpecificTgInfos(self.tgs_name, 'full')

        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp2_lan0 = self.tb_params['ecva2-lan0-ip']
        self.sp2_lan1 = self.tb_params['ecva2-lan0-ip']  # Unnecessary
        self.sp2_wan0 = self.tb_params['ecva2-wan0-ip']  # U
        self.sp2_wan1 = self.tb_params['ecva2-wan1-ip']  # U
        self.sp2_wan2 = self.tb_params['ecva2-wan1-ip']  # ***
        """
        self.sp2_lan0 = self.tb_params['cchao-ecva-lan0']
        self.sp2_lan1 = self.tb_params['cchao-ecva-lan1']
        self.sp2_wan0 = self.tb_params['cchao-ecva-wan0']
        self.sp2_wan1 = self.tb_params['cchao-ecva-wan1']
        self.sp2_wan2 = self.tb_params['cchao-ecva-wan2']
        """
        self.step.genInfo("self.sp2_lan0 = %s" % self.sp2_lan0)
        # self.step.genInfo( "self.sp2_lan1 = %s " % self.sp2_lan1)
        self.step.genInfo("self.sp2_wan0 = %s " % self.sp2_wan0)
        self.step.genInfo("self.sp2_wan1 = %s " % self.sp2_wan1)
        self.step.genInfo("self.sp2_wan2 = %s " % self.sp2_wan2)
        self.sp2wan0, self.sp2wan0_zero = self.sp2.SPNetwork(self.sp2_wan0)
        self.sp2routerid = self.sp2wan0 + '.100'
        self.sp2Lan0_with_zero = self.sp2wan0_zero + '/24'

        self.sp1_lan0 = self.tb_params['ecva1-lan0-ip']
        self.sp1_wan0 = self.tb_params['ecva1-wan0-ip']
        self.sp1_wan1 = self.tb_params['ecva1-wan1-ip']  # U
        self.sp1_wan2 = self.tb_params['ecva1-wan1-ip']  # ***
        """
        self.sp1_lan0 = self.tb_params['cchao-ecva2-lan0']
        self.sp1_wan0 = self.tb_params['cchao-ecva2-wan0']
        self.sp1_wan1 = self.tb_params['cchao-ecva2-wan1']
        self.sp1_wan2 = self.tb_params['cchao-ecva2-wan2']
        """
        self.step.genInfo("self.sp1_lan0 = %s" % self.sp1_lan0)
        # self.sp1_lan1 = self.tb_params['cchao-ecva2-lan1']
        # self.step.genInfo( "self.sp1_lan1 = %s " % self.sp1_lan1)
        self.step.genInfo("self.sp1_wan0 = %s " % self.sp1_wan0)
        self.step.genInfo("self.sp1_wan1 = %s " % self.sp1_wan1)
        self.step.genInfo("self.sp1_wan2 = %s " % self.sp1_wan2)

        self.lan0, self.lan0_zero = self.sp1.SPNetwork(self.sp1_lan0)
        self.wan0, self.wan0_zero = self.sp1.SPNetwork(self.sp1_wan0)
        self.wan1, self.wan1_zero = self.sp1.SPNetwork(self.sp1_wan1)
        self.wan2, self.wan2_zero = self.sp1.SPNetwork(self.sp1_wan2)
        self.sp1routerid = self.wan0 + '.100'
        self.sp1Lan0_with_zero = self.lan0_zero + '/24'

        self.sp1Wan0_with_zero = self.wan0_zero + '/24'
        self.sp1Wan1_with_zero = self.wan1_zero + '/24'
        self.sp1Wan2_with_zero = self.wan2_zero + '/24'

        self.vra1_g1 = self.tb_params['VR1-g1']
        self.vra1_g2 = self.tb_params['VR1-g2']
        self.step.genInfo("self.vra1_g1 = %s " % self.vra1_g1)
        self.step.genInfo("self.vra1_g2 = %s " % self.vra1_g2)
        self.vra1g1, self.vra1g1_zero = self.sp1.SPNetwork(self.vra1_g1)
        self.vra1g1_with_zero = self.vra1g1_zero + '/24'
        self.vra1g2, self.vra1g2_zero = self.sp1.SPNetwork(self.vra1_g2)
        self.vra1g2_with_zero = self.vra1g2_zero + '/24'
        self.step.genInfo("self.vra1g1: %s, self.vra1g1_zero: %s, self.vra1g1_with_zero: %s" % (
        self.vra1g1, self.vra1g1_zero, self.vra1g1_with_zero))
        self.step.genInfo("self.vra1g2: %s, self.vra1g2_zero: %s, self.vra1g2_with_zero: %s" % (
        self.vra1g2, self.vra1g2_zero, self.vra1g2_with_zero))
        self.vra1routerid = self.vra1g2 + '.100'

        self.vra2_g1 = self.tb_params['VR5-g1']
        self.vra2_g2 = self.tb_params['VR5-g2']
        # self.vra2_g1 = self.tb_params['VR2-g1']
        # self.vra2_g2 = self.tb_params['VR2-g2']
        self.step.genInfo("self.vra2_g1 = %s " % self.vra2_g1)
        self.step.genInfo("self.vra2_g2 = %s " % self.vra2_g2)
        self.vra2g1, self.vra2g1_zero = self.sp1.SPNetwork(self.vra2_g1)
        self.vra2g1_with_zero = self.vra2g1_zero + '/24'
        self.vra2g2, self.vra2g2_zero = self.sp1.SPNetwork(self.vra2_g2)
        self.vra2g2_with_zero = self.vra2g2_zero + '/24'
        self.step.genInfo("self.vra2g1: %s, self.vra2g1_zero: %s, self.vra2g1_with_zero: %s" % (
        self.vra2g1, self.vra2g1_zero, self.vra2g1_with_zero))
        self.step.genInfo("self.vra2g2: %s, self.vra2g2_zero: %s, self.vra2g2_with_zero: %s" % (
        self.vra2g2, self.vra2g2_zero, self.vra2g2_with_zero))
        self.vra2routerid = self.vra2g2 + '.100'

        self.vra3_g1 = self.tb_params['VR6-g1']
        self.vra3_g2 = self.tb_params['VR6-g2']
        # self.vra3_g1 = self.tb_params['VR3-g1']
        # self.vra3_g2 = self.tb_params['VR3-g2']
        self.step.genInfo("self.vra3_g1 = %s " % self.vra3_g1)
        self.step.genInfo("self.vra3_g2 = %s " % self.vra3_g2)
        self.vra3g1, self.vra3g1_zero = self.sp1.SPNetwork(self.vra3_g1)
        self.vra3g1_with_zero = self.vra3g1_zero + '/24'
        self.vra3g2, self.vra3g2_zero = self.sp1.SPNetwork(self.vra3_g2)
        self.vra3g2_with_zero = self.vra3g2_zero + '/24'
        self.step.genInfo("self.vra3g1: %s, self.vra3g1_zero: %s, self.vra3g1_with_zero: %s" % (
        self.vra3g1, self.vra3g1_zero, self.vra3g1_with_zero))
        self.step.genInfo("self.vra3g2: %s, self.vra3g2_zero: %s, self.vra3g2_with_zero: %s" % (
        self.vra3g2, self.vra3g2_zero, self.vra3g2_with_zero))
        self.vra3routerid = self.vra3g2 + '.100'

        self.tga1_eth1 = self.tb_params['tga1-eth1']
        # self.tga1_eth1 = self.tb_params['cchao-tga1-eth1']
        self.step.genInfo("self.tga1_eth1 = %s " % self.tga1_eth1)
        self.tga1Eth1, self.tga1_eth1_zero = self.sp1.SPNetwork(self.tga1_eth1)
        self.tga1Eth1_with_zero = self.tga1_eth1_zero + '/24'
        self.step.genInfo("self.tga1Eth1: %s, self.tga1_eth1_zero: %s, self.tga1Eth1_with_zero: %s" % (
        self.tga1Eth1, self.tga1_eth1_zero, self.tga1Eth1_with_zero))

        """
        self.tga2_eth1 = self.tb_params['cchao-tga2-eth1']  # R
        self.step.genInfo( "self.tga2_eth1 = %s " % self.tga2_eth1 )
        self.tga2Eth1, self.tga2_eth1_zero = self.sp1.SPNetwork(self.tga2_eth1)
        self.tga2Eth1_with_zero =  self.tga2_eth1_zero + '/24'  
        self.step.genInfo("self.tga2Eth1: %s, self.tga2_eth1_zero: %s, self.tga2Eth1_with_zero: %s" % (self.tga2Eth1, self.tga2_eth1_zero, self.tga2Eth1_with_zero))        
        """

        self.tgb1_eth1 = self.tb_params['tgb1-eth1']
        # self.tgb1_eth1 = self.tb_params['cchao-tgb1-eth1']
        self.step.genInfo("self.tgb1_eth1 = %s " % self.tgb1_eth1)
        self.tgb1Eth1, self.tgb1_eth1_zero = self.sp1.SPNetwork(self.tgb1_eth1)
        self.tgb1Eth1_with_zero = self.tgb1_eth1_zero + '/24'
        self.step.genInfo("self.tgb1Eth1: %s, self.tgb1_eth1_zero: %s, self.tgb1Eth1_with_zero: %s" % (
        self.tgb1Eth1, self.tgb1_eth1_zero, self.tgb1Eth1_with_zero))

        self.tgb2_eth1 = self.tb_params['tgb2-eth1']
        # self.tgb2_eth1 = self.tb_params['cchao-tgb2-eth1']
        self.step.genInfo("self.tgb2_eth1 = %s " % self.tgb2_eth1)
        self.tgb2Eth1, self.tgb2_eth1_zero = self.sp1.SPNetwork(self.tgb2_eth1)
        self.tgb2Eth1_with_zero = self.tgb2_eth1_zero + '/24'
        self.step.genInfo("self.tgb2Eth1: %s, self.tgb2_eth1_zero: %s, self.tgb2Eth1_with_zero: %s" % (
        self.tgb2Eth1, self.tgb2_eth1_zero, self.tgb2Eth1_with_zero))

        self.static1 = (lab_credentials.get('ip_0013'))
        self.static1_32 = self.static1 + '/32'
        self.static2 = (lab_credentials.get('ip_0017'))
        self.static2_32 = self.static2 + '/32'
        self.static3 = (lab_credentials.get('ip_0023'))
        self.static3_32 = self.static3 + '/32'

        """
        self.vrrpip = "<redacted-ip>"
        self.vrrpip_32 = "<redacted-ip>/32"
        self.vrrpip_24 = "<redacted-ip>/24"
        
        self.appName = "bgpreg-ecva"
        """
        self.vrrpip = (lab_credentials.get('ip_1655'))
        self.vrrpip_32 = (lab_credentials.get('ip_1655') + "/32")
        self.vrrpip_24 = (lab_credentials.get('ip_1654') + "/24")
        self.appName = "fwsgen-ecva2"
        self.spip1 = self.sps[0]["mgmt_addr"]
        self.spip2 = self.sps[1]["mgmt_addr"]

        self.init()
        self.beyond821 = compareApplianceVersion(self.spsessions[0], "8.2.1")

    def configVRRP(self, restore=False):
        if restore:
            self.step.genStep('Restore VRRP')
            spa_commands = ['no interface lan0 vrrp 50']
            list(map(lambda x: self.spsessions[0].execute(x), spa_commands))

            spc_commands = ['no interface lan0 vrrp 50']
            list(map(lambda x: self.spsessions[1].execute(x), spc_commands))
        else:
            self.step.genStep('Config VRRP')
            spa_commands = [('interface lan0 vrrp 50 ip ' + lab_credentials.get('ip_1655')),
                            'interface lan0 vrrp 50 admin up',
                            'no interface lan0 vrrp 50 debug packet-trace',
                            'interface lan0 vrrp 50 description ""',
                            'interface lan0 vrrp 50 preempt',
                            'interface lan0 vrrp 50 priority 130',
                            'interface lan0 vrrp 50 timers advertise 1',
                            'interface lan0 vrrp 50 timers holddown 10']
            list(map(lambda x: self.spsessions[0].execute(x), spa_commands))

            spc_commands = [('interface lan0 vrrp 50 ip ' + lab_credentials.get('ip_1655')),
                            'interface lan0 vrrp 50 admin up',
                            'no interface lan0 vrrp 50 debug packet-trace',
                            'interface lan0 vrrp 50 description ""',
                            'interface lan0 vrrp 50 preempt',
                            'interface lan0 vrrp 50 priority 120',
                            'interface lan0 vrrp 50 timers advertise 1',
                            'interface lan0 vrrp 50 timers holddown 10']
            list(map(lambda x: self.spsessions[1].execute(x), spc_commands))

    def NextHopSelf_VR2_ebgp_VR1_ibgp_VR3_ebgp(self):
        self.step.genStep(" Login VR2, VR1, VR3")
        # self.vr_names = ["VR2", "VR1", "VR3"]
        self.vr_names = ["VR5", "VR1", "VR6"]
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr2 = OSPF_VR_lib()
        self.vr1 = OSPF_VR_lib()
        self.vr3 = OSPF_VR_lib()

        v1 = self.vrs[0]['vr_sess'].execute("enable", timeout=180)
        v1 = self.vrs[0]['vr_sess'].execute("terminal length 0", timeout=180)
        v1 = self.vrs[1]['vr_sess'].execute("enable", timeout=180)
        v1 = self.vrs[1]['vr_sess'].execute("terminal length 0", timeout=180)
        v1 = self.vrs[2]['vr_sess'].execute("enable", timeout=180)
        v1 = self.vrs[2]['vr_sess'].execute("terminal length 0", timeout=180)

        self.step.genInfo(" Clean up VR2 config if there is bgp or ospf config. ")
        out1 = self.vrs[0]['vr_sess'].execute("show run", timeout=180)
        self.vrs[0]['vr_sess'].execute("config t", timeout=180)
        m1 = re.search(r'router bgp \d+', out1)
        if m1 != None:
            self.step.genInfo("Match BGP")
            self.step.genInfo(m1.group())
            v1 = 'no ' + m1.group()
            self.step.genInfo(v1)
            self.vrs[0]['vr_sess'].execute(v1, timeout=180)
        m2 = re.search(r'router ospf \d+', out1)
        if m2 != None:
            self.step.genInfo("Match OSPF")
            self.step.genInfo(m2.group())
            v2 = 'no ' + m2.group()
            self.step.genInfo(v2)
            self.vrs[0]['vr_sess'].execute(v2, timeout=180)
        self.vrs[0]['vr_sess'].execute("exit", timeout=180)

        self.step.genInfo(" Clean up VR1 config if there is bgp or ospf config. ")
        out1 = self.vrs[1]['vr_sess'].execute("show run", timeout=180)
        self.vrs[1]['vr_sess'].execute("config t", timeout=180)
        m1 = re.search(r'router bgp \d+', out1)
        if m1 != None:
            self.step.genInfo("Match BGP")
            self.step.genInfo(m1.group())
            v1 = 'no ' + m1.group()
            self.step.genInfo(v1)
            self.vrs[1]['vr_sess'].execute(v1, timeout=180)
        m2 = re.search(r'router ospf \d+', out1)
        if m2 != None:
            self.step.genInfo("Match OSPF")
            self.step.genInfo(m2.group())
            v2 = 'no ' + m2.group()
            self.step.genInfo(v2)
            self.vrs[1]['vr_sess'].execute(v2, timeout=180)
        self.vrs[1]['vr_sess'].execute("exit", timeout=180)

        self.step.genInfo(" Clean up VR3 config if there is bgp or ospf config. ")
        out1 = self.vrs[2]['vr_sess'].execute("show run", timeout=180)
        self.vrs[2]['vr_sess'].execute("config t", timeout=180)
        m1 = re.search(r'router bgp \d+', out1)
        if m1 != None:
            self.step.genInfo("Match BGP")
            self.step.genInfo(m1.group())
            v1 = 'no ' + m1.group()
            self.step.genInfo(v1)
            self.vrs[2]['vr_sess'].execute(v1, timeout=180)
        m2 = re.search(r'router ospf \d+', out1)
        if m2 != None:
            self.step.genInfo("Match OSPF")
            self.step.genInfo(m2.group())
            v2 = 'no ' + m2.group()
            self.step.genInfo(v2)
            self.vrs[2]['vr_sess'].execute(v2, timeout=180)
        self.vrs[2]['vr_sess'].execute("exit", timeout=180)

    def original_AD_values(self):
        self.ospfc = ['system admin-distance subnet-shared 10']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance ebgp 25']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance ibgp 20']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance local 1']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance ospf 20']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance remote-bgp 20']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance remote-ospf 20']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system auto-subnet bgp-redistribute disable', 'system auto-subnet ospf-redistribute disable',
                      'no ospf redistribute bgp', 'no bgp redistribute ospf']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['system admin-distance subnet-shared 10']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance ebgp 25']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance ibgp 20']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance local 1']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance ospf 20']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance remote-bgp 20']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance remote-ospf 20']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc1 = ['system auto-subnet bgp-redistribute disable', 'system auto-subnet ospf-redistribute disable',
                       'no ospf redistribute bgp', 'no bgp redistribute ospf']
        self.sp2.config_SP_OSPF(self.ospfc1)

    def config_VR2_SP1Wan2_ebgp(self):
        self.vr4cli = ["config t", "router bgp 250", "bgp router-id %s" % self.vra2routerid,
                       "neighbor %s remote-as 120" % self.sp1_wan2,
                       "neighbor %s soft-reconfiguration inbound" % self.sp1_wan2, "exit", "exit"]
        for x in self.vr4cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        if self.beyond821:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp1routerid, 'bgp asn 120',
                          'bgp neighbor %s remote-as 250' % self.vra2_g1,
                          'bgp neighbor %s type PE-router' % self.vra2_g1,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_pe inbound' % self.vra2_g1,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_pe outbound' % self.vra2_g1,
                          'bgp enable']
        else:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp1routerid, 'bgp asn 120',
                          'bgp neighbor %s remote-as 250 pe-router' % self.vra2_g1, 'bgp enable']

        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep("Verify SP1 Wan2, VRA2 eBGP is established ")
        bgpup = self.sp1.ChkBGPState(self.vra2_g1)
        if bgpup == 1:
            self.step.genInfo(' == SP1 Wan2 ebgp with VRA2 is UP.')
        else:
            self.step.genInfo('== SP1 Wan2 ebgp with VRA2 is NOT up. ==')
            assert_equal(bgpup, '1')

    def config_VR1_SP1Lan0_SP2Lan0_ibgp(self):
        self.vr6cli = ["config t", "router bgp 120", "bgp router-id %s" % self.vra1routerid,
                       "neighbor %s remote-as 120" % self.vrrpip,
                       "neighbor %s soft-reconfiguration inbound" % self.vrrpip, "exit", "exit"]
        for x in self.vr6cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)

        if self.beyond821:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp1routerid, 'bgp asn 120',
                          'bgp neighbor %s remote-as 120' % self.vra1_g1,
                          'bgp neighbor %s type Branch' % self.vra1_g1,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.vra1_g1,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.vra1_g1,
                          'bgp enable',
                          'no bgp redistribute ospf']
        else:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp1routerid, 'bgp asn 120',
                          'bgp neighbor %s remote-as 120 branch' % self.vra1_g1, 'bgp enable',
                          'no bgp redistribute ospf']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep("Verify SP1 Lan0, VRA1 iBGP is established ")
        bgpup = self.sp1.ChkBGPState(self.vra1_g1)
        if bgpup == 1:
            self.step.genInfo(' == SP1 Lan0 ibgp with VRA1 is UP.')
        else:
            self.step.genInfo('== SP1 Lan0 ibgp with VRA1 is NOT up. ==')
            assert_equal(bgpup, '1')

        if self.beyond821:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp2routerid, 'bgp asn 120',
                          'bgp neighbor %s remote-as 120' % self.vra1_g1,
                          'bgp neighbor %s type Branch' % self.vra1_g1,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.vra1_g1,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.vra1_g1,
                          'bgp enable',
                          'no bgp redistribute ospf']
        else:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp2routerid, 'bgp asn 120',
                          'bgp neighbor %s remote-as 120 branch' % self.vra1_g1, 'bgp enable',
                          'no bgp redistribute ospf']
        self.sp2.config_SP_OSPF(self.ospfc)

        # self.step.genStep("Verify SP2 Lan0, VRA1 iBGP is established ")
        # bgpup=self.sp2.ChkBGPState(self.vra1_g1)
        # if bgpup == 1:
        #    self.step.genInfo(' == SP2 Lan0 ibgp with VRA1 is UP.')
        # else:
        #    self.step.genInfo('== SP1 Lan0 ibgp with VRA1 is NOT up. ==')
        #    assert_equal(bgpup, '1')                        

    def config_VR3_SP2Wan2_ebgp(self):
        self.vr4cli = ["config t", "router bgp 350", "bgp router-id %s" % self.vra3routerid,
                       "neighbor %s remote-as 120" % self.sp2_wan2,
                       "neighbor %s soft-reconfiguration inbound" % self.sp2_wan2, "exit", "exit"]
        for x in self.vr4cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        if self.beyond821:
            self.ospfc = ['bgp asn 120', 'bgp neighbor %s remote-as 350' % self.vra3_g1,
                          'bgp neighbor %s type PE-router' % self.vra3_g1,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_pe inbound' % self.vra3_g1,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_pe outbound' % self.vra3_g1,
                          'bgp enable']
        else:
            self.ospfc = ['bgp asn 120', 'bgp neighbor %s remote-as 350 pe-router' % self.vra3_g1, 'bgp enable']
        self.sp2.config_SP_OSPF(self.ospfc)

        self.step.genStep("Verify SP2 Wan2, VRA3 eBGP is established ")
        bgpup = self.sp2.ChkBGPState(self.vra3_g1)
        if bgpup == 1:
            self.step.genInfo(' == SP2 Wan2 ebgp with VRA3 is UP.')
        else:
            self.step.genInfo('== SP2 Wan2 ebgp with VRA3 is NOT up. ==')
            assert_equal(bgpup, '1')

    '''
    def delete_VR6_VR7_SP1Lan2_ibgp(self):
        self.vr6cli = ["config t", "no router bgp 120", "exit"]
        for x in self.vr4cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)    

        self.vr7cli = ["config t", "no router bgp 120", "exit"]
        for x in self.vr4cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)    
            

        #self.ospfc=['no bgp neighbor %s remote-as 120 branch' % self.vra6_g2, 'no bgp asn 120', 'bgp disable']
        self.ospfc=['no bgp neighbor %s ' % self.vra6_g2, 'no bgp neighbor %s ' % self.vra7_g2]
        self.sp1.config_SP_OSPF(self.ospfc)               
    '''

    def VR2_redistribute_to_SP1_250(self):

        vrc1 = ['config t', 'router bgp 250', 'redistribute connect', 'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

    def VR3_redistribute_to_SP2_350(self):

        vrc1 = ['config t', 'router bgp 350', 'redistribute connect', 'exit', 'exit']
        for x in vrc1:
            self.vrs[2]['vr_sess'].execute(x)

    def SP1_has_VR2_route(self):
        count = found = 0
        while count < 12:
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.vra2g2_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s in SP1 subnet route table " % self.vra2g2_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s in SP1 subnet route table " % self.vra2g2_with_zero)
            count = count + 1

        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s in SP1 subnet route table " % self.vra2g2_with_zero)
            raise AssertionError(" == Not find %s in SP1 subnet route table " % self.vra2g2_with_zero)

    def SP2_has_VR3_route(self):
        count = found = 0
        while count < 12:
            time.sleep(10)
            flag1 = self.sp2.Show_Subnet_Dump(self.vra3g2_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s in SP2 subnet route table " % self.vra3g2_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s in SP2 subnet route table " % self.vra3g2_with_zero)
            count = count + 1
        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s in SP2 subnet route table " % self.vra3g2_with_zero)
            raise AssertionError(" == Not find %s in SP2 subnet route table " % self.vra3g2_with_zero)

    def SP1_has_VR1_route(self):
        count = 0
        while count < 12:
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.static3_32)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s in SP1 subnet route table " % self.static3_32)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s in SP1 subnet route table " % self.static3_32)
            count = count + 1

        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s in SP1 subnet route table " % self.static3_32)
            raise AssertionError(" == Not find %s in SP1 subnet route table " % self.static3_32)

    def VR1_has_VR2_route(self):
        vrc1 = ['show ip bgp']
        for x in vrc1:
            out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
        self.rtn1 = self.vr1.parse_Ip_BGP_route(out1)
        self.step.genInfo(json.dumps(self.rtn1, indent=4))
        return self.rtn1

    def VR1_has_VR3_route(self):
        vrc1 = ['show ip bgp']
        for x in vrc1:
            out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
        self.rtn1 = self.vr1.parse_Ip_BGP_route(out1)
        self.step.genInfo(json.dumps(self.rtn1, indent=4))
        return self.rtn1

    def VR1_has_VR3_route_nexthop_ip(self):
        self.vrc1 = ['show ip bgp %s' % self.vra3g2_with_zero]
        for x in self.vrc1:
            self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)

        self.nexthopT = self.vr1.Show_Ip_BGP_route(self.out1, self.vrrpip)
        self.step.genInfo(" The nexthop : %s " % self.nexthopT)
        return self.nexthopT

    def VR6_has_VR5_route_nexthop_ip_static2(self):
        self.vrc1 = ['show ip bgp %s' % self.static2_32]
        for x in self.vrc1:
            self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)

        self.vr5static2 = self.vr6.Show_Ip_BGP_route(self.out1, self.sp1_lan2)
        self.step.genInfo(" The nexthop : %s " % self.vr5static2)
        return self.vr5static2

    def VR2_has_VR5_route_nexthop_ip_static2(self):
        self.vrc1 = ['show ip bgp %s' % self.static2_32]
        for x in self.vrc1:
            self.out1 = self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.vr5static2 = self.vr6.Show_Ip_BGP_route(self.out1, self.sp1_lan0)
        self.step.genInfo(" The nexthop : %s " % self.vr5static2)
        return self.vr5static2

    def VR6_has_VR5_route_nexthop_ip(self):
        self.vrc1 = ['show ip bgp %s' % self.static2_32]
        for x in self.vrc1:
            self.out1 = self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.nexthopT = self.vr6.Show_Ip_BGP_route(self.out1, self.sp1_lan2)
        self.step.genInfo(" The nexthop : %s " % self.nexthopT)
        return self.nexthopT

    def VR6_has_VR1_route_nexthop_ip(self):
        self.vrc1 = ['show ip bgp %s' % self.static3_32]
        for x in self.vrc1:
            self.out1 = self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.nexthopT = self.vr6.Show_Ip_BGP_route(self.out1, self.sp1_lan2)
        self.step.genInfo(" The nexthop : %s " % self.nexthopT)
        return self.nexthopT

    def VR2_has_VR4_route_nexthop_ip(self):
        self.vrc1 = ['show ip bgp %s' % self.static1_32]
        for x in self.vrc1:
            self.out1 = self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.nexthopVR2 = self.vr2.Show_Ip_BGP_route(self.out1, self.sp1_lan0)
        self.step.genInfo(" The nexthop : %s " % self.nexthopVR2)
        return self.nexthopVR2

    def VR7_has_VR4_route_nexthop_ip(self):
        self.vrc1 = ['show ip bgp %s' % self.static1_32]
        for x in self.vrc1:
            self.out1 = self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.nexthopVR7 = self.vr7.Show_Ip_BGP_route(self.out1, self.sp1_lan2)
        self.step.genInfo(" The nexthop : %s " % self.nexthopVR7)
        return self.nexthopVR7

    def SP1_VR1_nexthopself_status(self):
        nextstatus = self.sp1.NextHop_Self_status(self.vra1_g1)
        return nextstatus

    def SP2_VR1_nexthopself_status(self):
        nextstatus = self.sp2.NextHop_Self_status(self.vra1_g1)
        return nextstatus

    def SP1_VR2_nexthopself_status(self):
        # bgpD = self.sp1.getBGPInfo()
        # self.step.genInfo(json.dumps(bgpD, indent = 4))
        nextstatus = self.sp1.NextHop_Self_status(self.vra2_g2)
        return nextstatus

    def AAtearDown(self):
        self.__cleanup_ping()
        self.__cleanup_Overlay(self.ol)
        self.ospfc = ['no system router rtr4 ip %s label' % self.sp2_wan0]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no system router rtr4 ip %s label' % self.sp1_wan0]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no system router rtr5 ip %s label' % self.sp1_wan1]
        self.sp1.config_SP_OSPF(self.ospfc)

        vrc4 = ['config t', 'no router bgp 1000']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc5 = ['config t', 'no router bgp 1000']
        for x in vrc5:
            self.vrs[1]['vr_sess'].execute(x)

        self.ospfc = ['no bgp graceful-restart enable', 'no bgp asn 100', 'no bgp 1000',
                      'no bgp neighbor %s ' % self.crouter_vrrp_ip, 'bgp disable']
        self.sp2.config_SP_OSPF(self.ospfc)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
