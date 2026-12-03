import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase5,
    pytest.mark.port_flexibility1_1,
    pytest.mark.TestPortFlexibilityDualInlineRouter1VLANPerInterfaceBondingwan0wan1ToServer,
    pytest.mark.running_on_vxa_vxb,
    pytest.mark.skip()
]
class TestPortFlexibilityDualInlineRouter1VLANPerInterfaceBondingwan0wan1ToServer(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3685:Change from Dual Inline Router 1 VLAN per interface, bonding wan0wan1 to server
    author: xtu
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb"])  # This name is from Components section
    
    def init(self):
        self.target_mode = 'server'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tgs[1]['datapath_ip']]]
        self.reboot_required = False
        self.vm_config_required = False
        self.flow_test_required = True

    def getOrigModeConfig(self):
        return ['no system routing inline', 'no system bonding interface bwan0'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def before(self):
        self.step.genStep("Pre-setup: Switch appliance to original mode - Dual Inline Router, 1 VLAN lan0, 1 VLAN lan1, 1 VLAN wan0, 1 VLAN wan1  mode.")
        self.reboot()
        self.changeVmNic(False)  # Switch to bridge mgmt label "VM Network"
        self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
        self.spsessions[0].close()
        time.sleep(100)
        self.spsessions[0] = ApplianceSession(self.sps[0])

        ip3 = self.tb_para["SP1_APPIP"]
        nexthop3 = re.findall(r'.*\.', ip3)[0] + '1'

        ip1 = self.tb_para["SP16_APPIP"]
        nexthop1 = "0.0.0.0"
        ip2 = self.tb_para["SP17_APPIP"]
        nexthop2 = "0.0.0.0"

        vid1 = self.tb_para['SP13_VLANID']
        vid2 = self.tb_para['SP14_VLANID']
        vid3 = self.tb_para['SP10_VLANID']
        vid4 = self.tb_para['SP11_VLANID']
        vip1 = self.tb_para['SP13_VLANIP']
        vnh1 = "0.0.0.0"
        vip2 = self.tb_para['SP14_VLANIP']
        vnh2 = "0.0.0.0"
        vip3 = self.tb_para['SP10_VLANIP']
        vnh3 = re.findall(r'.*\.', vip3)[0] + '1'
        vip4 = self.tb_para['SP11_VLANIP']
        vnh4 = re.findall(r'.*\.', vip4)[0] + '1'

        self.configureInlineRouteMode(self.spsessions[0], [ip1, ip2], [nexthop1, nexthop2], ['lan0', 'lan1'])
        self.spsessions[0].execute("system bonding interface bwan0 portlist wan0,wan1")
        self.spsessions[0].execute("system router rtr3 create interface bwan0 wan")
        self.spsessions[0].execute("system router rtr3 ip %s /24 nexthop %s vlan 0" % (ip3, nexthop3))
        self.spsessions[0].execute("system router rtr3 ip %s inbound-max-bw 0" % (ip3))
        self.spsessions[0].execute("system router rtr3 ip %s outbound-max-bw 1000" % (ip3))

        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop %s vlan %s" % (vip1, vnh1, vid1))
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % (vip1))
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 1000" % (vip1))
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan %s" % (vip2, vnh2, vid2))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % (vip2))
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 1000" % (vip2))
        self.spsessions[0].execute("system router rtr4 create interface wan0 wan")
        self.spsessions[0].execute("system router rtr4 ip %s /24 nexthop %s vlan %s" % (vip3, vnh3, vid3))
        self.spsessions[0].execute("system router rtr4 ip %s inbound-max-bw 0" % (vip3))
        self.spsessions[0].execute("system router rtr4 ip %s outbound-max-bw 1000" % (vip3))
        self.spsessions[0].execute("system router rtr5 create interface wan1 wan")
        self.spsessions[0].execute("system router rtr5 ip %s /24 nexthop %s vlan %s" % (vip4, vnh4, vid4))
        self.spsessions[0].execute("system router rtr5 ip %s inbound-max-bw 0" % (vip4))
        self.spsessions[0].execute("system router rtr5 ip %s outbound-max-bw 1000" % (vip4))
        self.spsessions[0].execute("write memory")

        self.reboot()

        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.spsessions[0].close()
        time.sleep(30)
        self.spsessions[0] = ApplianceSession(self.sps[0])

        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'router-inline')
        assert_true(ip1 in sys_info['IP Address (lan0)'])
        assert_true(ip2 in sys_info['IP Address (lan1)'])
        assert_true(ip3 in sys_info['IP Address (bwan0)'])
        assert_equal(sys_info['Bonding Enabled'], 'yes')

    def switchMode(self):
        self.step.genStep("Switch appliance from Dual Inline Router, 1 VLAN lan0, 1 VLAN lan1, 1 VLAN wan0, 1 VLAN wan1  mode to Server mode.")
        self.spsessions[0].execute("no system routing inline")
        self.spsessions[0].execute("no system bonding interface bwan0")
        self.spsessions[0].execute("system mode server")
        self.spsessions[0].execute("write memory")
        self.reboot()
        self.restoreVmNetwork()
        self.sps[0]['mgmt_addr'] = str(dict(ApMgmGlobals.getApplianceByIndex(self.spa))['mgmt_addr'])
        self.spsessions[0].close()
        time.sleep(150)
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def configTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; sleep 5; ifup eth1")
        time.sleep(10)
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1; ifdown eth1:2")


    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()

    def test_PortFlexibilityDualInlineRouter1VLANPerInterfaceBondingwan0wan1ToServer(self):
        self.systemVxoaPortFlexibilityTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            # Abort traffic and restore network configuration on TG
            if self.flow_test_required:
                abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
                pingAbort(self.tgs[0])
            self.restoreTgNetwork()
            clearAllTgInfos(self.tgs_info)

            # Restore route policy, tunnel, system mode
            if self.flow_test_required:
                list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
                resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
            time.sleep(15)
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            self.reboot()
            list(map(lambda x: x.close(), self.spsessions))
            # Restore vm configuration
            self.restoreVmNetwork()
            time.sleep(100)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)