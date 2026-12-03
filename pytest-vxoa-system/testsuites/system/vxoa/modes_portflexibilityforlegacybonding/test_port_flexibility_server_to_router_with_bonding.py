import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase3,
    pytest.mark.port_flexibility1_4,
    pytest.mark.TestPortFlexibilityServerToRouterWithBonding,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityServerToRouterWithBonding(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3217:Change from Server to Router with Bonding
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb"])  # This name is from Components section
    
    def init(self):
        self.target_mode = 'router'
        self.reboot_required = True
        self.vm_config_required = True
        self.bonding_enabled = True
        self.flow_test_required = False

    def getOrigModeConfig(self):
        return ['system bonding disable'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Server to Router with bonding mode.")
        ip = self.tgs[0]['app_ip']
        nh = re.findall(r'.*\.', ip)[0] + '1'
        # Appliance will become disconnected as soon as bonding is enabled when switching to router mode
        # So will not enable bonding in this phase
        self.spsessions[0].execute("system mode router ip %s /24 nexthop %s" % (ip, nh), timeout = 100)
        self.spsessions[0].execute("write memory", timeout = 100)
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
        self.spsessions[0].execute("reboot noconfirm")
        self.spsessions[0].close()

    def test_PortFlexibilityServerToRouterWithBonding(self):
        self.systemVxoaPortFlexibilityTemp()
