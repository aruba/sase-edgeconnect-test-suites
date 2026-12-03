import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase1,
    pytest.mark.port_flexibility2_1,
    pytest.mark.TestChangeFromInlineRouterToBridgeWithBonding,
    pytest.mark.running_on_vxc_vxd
]
class TestChangeFromInlineRouterToBridgeWithBonding(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3239:Change from Inline Router to Bridge with Bonding.
    author: ytan
    """
    def init_sps(self):
        self.spa = 'd'
        self.spb = 'c'

    def init(self):
        self.target_mode = 'bridge'
        self.flow_test_required = False
        self.reboot_required = True
        self.bonding_enabled = True

    def before(self):
        self.step.genStep("Pre-setup: switch to original mode - inline-router mode.")
        for interface in ['lan1', 'wan1']:
            router = [x for x in self.sps[0]['init_script'].split('\r\n') if 'system router' in x and interface in x][0].split()[2]
            self.spsessions[0].execute('no system router %s' % router)
        self.spsessions[0].execute("write memory")

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x] + ['system bonding disable']
    
    def switchMode(self):
        self.step.genStep("Change to bridge mode on appliance")
        self.spsessions[0].execute("system mode bridge ip %s 255.255.255.0 nexthop %s"%(self.tb_para["SP4_APPIP"], self.__getNextHop(self.tb_para["SP4_APPIP"])))
        self.spsessions[0].execute("write memory")
        # Because of bug 31783, flowing steps were added.
        time.sleep(90)
        self.reboot()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        # Because of bug 31783, above steps were added.
        self.spsessions[0].execute("system bonding enable")
        self.spsessions[0].execute("write memory")

    def __getNextHop(self, ip):
        return '.'.join(re.split(r'\.',ip)[0:3]) + ".1"

    def test_ChangeFromInlineRouterToBridgeWithBonding(self):
        self.systemVxoaPortFlexibilityTemp()



