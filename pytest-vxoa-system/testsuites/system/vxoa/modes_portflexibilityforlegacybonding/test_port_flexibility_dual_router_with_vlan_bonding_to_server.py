import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase5,
    pytest.mark.port_flexibility1_3,
    pytest.mark.TestPortFlexibilityDualRouterVLANBondingToServer,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityDualRouterVLANBondingToServer(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3676:Change from Dual Router, 1 VLAN wan0, 1 VLAN wan1 with Bonding to Server
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb"])  # This name is from Components section
    
    def init(self):
        self.target_mode = 'server'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tgs[1]['datapath_ip']]]
        self.vm_config_required = False
        self.reboot_required = False
        self.flow_test_required = True
        self.sp_version = getApplianceVersion(self.spsessions[0])

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def before(self):
        self.step.genStep("Pre-setup: Switch appliance to original mode - dual router 1 VLAN per interface mode.")
        ip = self.tgs[0]['app_ip']
        nh = re.findall(r'.*\.', ip)[0] + '1'
        vid = self.tb_para['SP10_VLANID']
        vip = self.tb_para['SP10_VLANIP']
        vnh = re.findall(r'.*\.', vip)[0] + '1'

        ip2 = self.tb_para["SP11_APPIP"]
        nh2 = re.findall(r'.*\.', ip2)[0] + '1'
        vid2 = self.tb_para['SP11_VLANID']
        vip2 = self.tb_para['SP11_VLANIP']
        vnh2 = re.findall(r'.*\.', vip2)[0] + '1'

        self.reboot()
        self.changeVmNic(False)  # Switch to bridge mgmt label "VM Network"
        self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
        self.spsessions[0].close()
        time.sleep(100)
        self.spsessions[0] = ApplianceSession(self.sps[0])

        if self.sp_version.startswith('8.0'):
            self.spsessions[0].execute("system mode router wan0 %s /24 nh %s wan1 %s /24 nh %s" % (ip, nh, ip2, nh2))
            self.spsessions[0].execute("interface wan0.%s ip address %s /24 nexthop %s" % (vid, vip, vnh))
            self.spsessions[0].execute("interface wan1.%s ip address %s /24 nexthop %s" % (vid2, vip2, vnh2))
            self.spsessions[0].execute("write memory")
        else:
            self.configureRouteMode(self.spsessions[0], [ip, ip2], [nh, nh2], ['wan0', 'wan1'])
            self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop %s vlan %s" % (vip, vnh, vid))
            self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan %s" % (vip2, vnh2, vid2))
            self.spsessions[0].execute("write memory")

        self.reboot()
        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.spsessions[0].close()
        time.sleep(50)
        self.spsessions[0] = ApplianceSession(self.sps[0])

        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'router')
        assert_true(ip in sys_info['IP Address (wan0)'])
        assert_true(ip2 in sys_info['IP Address (wan1)'])

        self.spsessions[0].execute("system bonding enable")
        self.spsessions[0].execute("write memory")
        self.reboot()
        time.sleep(90)
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['Bonding Enabled'], "yes")

    def switchMode(self):
        self.step.genStep("Switch appliance from Router 1 VLAN mode to Server mode.")
        self.spsessions[0].execute("system mode server")
        self.spsessions[0].execute("write memory")
        self.reboot()
        self.restoreVmNetwork()
        self.sps[0]['mgmt_addr'] = str(dict(ApMgmGlobals.getApplianceByIndex(self.spa))['mgmt_addr'])
        self.spsessions[0].close()
        time.sleep(120)
        self.spsessions[0] = ApplianceSession(self.sps[0])

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot noconfirm")
        self.spsessions[0].close()

    def configTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; sleep 5; ifup eth1")
        time.sleep(10)
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1; ifdown eth1:2")

    def test_PortFlexibilityDualRouterVLANBondingToServer(self):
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

            self.spsessions[0].close()
            self.spsessions[0] = ApplianceSession(self.sps[0])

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
