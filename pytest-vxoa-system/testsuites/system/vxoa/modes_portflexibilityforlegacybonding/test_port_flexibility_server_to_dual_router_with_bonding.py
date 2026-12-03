import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase3,
    pytest.mark.port_flexibility1_2,
    pytest.mark.TestPortFlexibilityServerToDualRouterWithBonding,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityServerToDualRouterWithBonding(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3219:Change from Server to Dual Router with Bonding
    author: xtu
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb"])  # This name is from Components section
    
    def init(self):
        self.target_mode = 'router'
        self.reboot_required = True
        self.bonding_enabled = True
        self.vm_config_required = True
        self.flow_test_required = False
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']],[self.tb_para["SP11_APPIP"], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG1_DPIP'], self.tgs[1]['datapath_ip']],[self.tb_para['TG12_DPIP'], self.tgs[1]['datapath_ip']]]

    def getOrigModeConfig(self):
        return ['system bonding disable'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Server to Dual Router mode with bonding mode.")
        ip1 = self.wanIPs[0][0]
        nh1 = re.findall(r'.*\.', ip1)[0] + '1'
        ip2 = self.wanIPs[1][0]
        nh2 = re.findall(r'.*\.', ip2)[0] + '1'
        # Appliance will become disconnected as soon as bonding is enabled when switching to router mode
        # So will not enable bonding in this phase
        self.spsessions[0].execute("system mode router wan0 %s /24 nh %s wan1 %s /24 nh %s" % (ip1,nh1,ip2,nh2))
        self.spsessions[0].execute("write memory")
        self.reboot()
        self.configVmNetwork()
        # Mgmt ip will be changed to <redacted-ip> after switching to router mode
        self.sps[0]['mgmt_addr'] = self.drive_data['new_mgmtip'][0]
        self.spsessions[0] = ApplianceSession(self.sps[0])
        # Enable bonding after appliance comes to Router mode
        self.spsessions[0].execute("system bonding enable")
        self.spsessions[0].execute("write memory")

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()

    def test_PortFlexibilityServerToDualRouterWithBonding(self):
        self.systemVxoaPortFlexibilityTemp()