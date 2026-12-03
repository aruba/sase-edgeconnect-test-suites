import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase5,
    pytest.mark.port_flexibility1_1,
    pytest.mark.TestPortFlexibilityInlineRouter1VLANPerInterfaceToServer,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityInlineRouter1VLANPerInterfaceToServer(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3674:Change from Inline Router, 1 VLAN wan0, 1 vlan lan0 to server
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
        self.vm_config_required = True
        self.flow_test_required = True
        self.sp_version = getApplianceVersion(self.spsessions[0])

    def getOrigModeConfig(self):
        return ['no system routing inline'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def before(self):
        self.step.genStep("Pre-setup: Switch appliance to original mode - Inline Router 1 VLAN per interface mode.")
        ip2 = self.tb_para["SP1_APPIP"]
        nexthop2 = re.findall(r'.*\.', ip2)[0] + '1'

        ip1 = self.tb_para["SP16_APPIP"]
        nexthop1 = "0.0.0.0"

        vid1 = self.tb_para['SP13_VLANID']
        vid2 = self.tb_para['SP10_VLANID']
        vip1 = self.tb_para['SP13_VLANIP']
        vnh1 = "0.0.0.0"
        vip2 = self.tb_para['SP10_VLANIP']
        vnh2 = re.findall(r'.*\.', vip2)[0] + '1'

        self.reboot()
        self.changeVmNic(False)  # Switch to bridge mgmt label "VM Network"
        self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
        self.spsessions[0].close()
        time.sleep(100)
        self.spsessions[0] = ApplianceSession(self.sps[0])

        self.configureInlineRouteMode(self.spsessions[0], [ip1, ip2], [nexthop1, nexthop2], ['lan0', 'wan0'])

        self.configureVlan(self.spsessions[0], [vip1, vip2], [vnh1, vnh2], [vid1, vid2])

        self.spsessions[0].execute("write memory")

        if self.sp_version.startswith('8.0'):
            self.reboot()
            self.changeVmNic(False)  # Switch to other modes mgmt label "VM Network"

            self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
            self.spsessions[0] = ApplianceSession(self.sps[0])

        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'router-inline')
        assert_true(ip1 in sys_info['IP Address (lan0)'])
        assert_true(ip2 in sys_info['IP Address (wan0)'])
        
    def switchMode(self):
        self.step.genStep("Switch appliance from Inline Router 1 VLAN per interface mode to Server mode.")
        self.spsessions[0].execute("no system routing inline")
        self.spsessions[0].execute("system mode server")
        self.spsessions[0].execute("write memory")
        self.reboot()
        self.restoreVmNetwork()
        self.sps[0]['mgmt_addr'] = str(dict(ApMgmGlobals.getApplianceByIndex(self.spa))['mgmt_addr'])
        self.spsessions[0].close()
        time.sleep(100)
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.reboot_required = False

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()

    def test_PortFlexibilityInlineRouter1VLANPerInterfaceToServer(self):
        self.systemVxoaPortFlexibilityTemp()

    def configTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; sleep 5; ifup eth1")
        time.sleep(10)
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1; ifdown eth1:2")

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
