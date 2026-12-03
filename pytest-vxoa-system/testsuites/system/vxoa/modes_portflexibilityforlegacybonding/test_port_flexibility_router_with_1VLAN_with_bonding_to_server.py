import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase5,
    pytest.mark.TestPortFlexibilityRouter1VLANWithBondingToServer,
    pytest.mark.running_on_vxa_vxb,
    pytest.mark.skip()
]
class TestPortFlexibilityRouter1VLANWithBondingToServer(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3657:Change from Router 1 VLAN with Bonding to Server
    author: xtu
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
    
    def init(self):
        self.target_mode = 'server'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tgs[1]['datapath_ip']]]
        self.reboot_required = True
        self.vm_config_required = True

    def getOrigModeConfig(self):
        return ['system bonding disable'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def before(self):
        self.step.genStep("Pre-setup: Switch appliance to original mode - router 1 VLAN with bonding.")
        ip = self.tgs[0]['app_ip']
        nh = re.findall(r'.*\.', ip)[0] + '1'
        vid = self.tb_para['SP10_VLANID']
        vip = self.tb_para['SP10_VLANIP']
        vnh = re.findall(r'.*\.', vip)[0] + '1'
        self.spsessions[0].execute("system bonding enable")
        self.spsessions[0].execute("system mode router ip %s /24 nexthop %s" % (ip, nh))
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % ip)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 1000" % ip)
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop %s vlan %s" % (vip, vnh, vid))
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % vip)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 1000" % vip)
        self.spsessions[0].execute("write memory")

        # Mgmt ip will be changed to <redacted-ip> after switching to router mode
        self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
        self.reboot()
        self.changeVmNic(False)
        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.spsessions[0].close()
        time.sleep(100)
        self.spsessions[0] = ApplianceSession(self.sps[0])
        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'router')
        assert_true(ip in sys_info['IP Address (bwan0)'])

    def switchMode(self):
        self.step.genStep("Switch appliance from Router 1 VLAN with bonding mode to Server mode.")
        self.spsessions[0].execute("system bonding disable")
        self.spsessions[0].execute("system mode server")
        self.spsessions[0].execute("write memory")

        self.sps[0]['mgmt_addr'] = str(dict(ApMgmGlobals.getApplianceByIndex(self.spa))['mgmt_addr'])

    def configVmNetwork(self):
        self.changeVmNic(True) # Switch to server mgmt label "wan0-vxa"
        time.sleep(100)

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()

    def test_PortFlexibilityRouter1VLANWithBondingToServer(self):
        self.systemVxoaPortFlexibilityTemp()
