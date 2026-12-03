import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase5,
    pytest.mark.port_flexibility1_1,
    pytest.mark.TestPortFlexibilityServerToBridgeWithVLANBonding,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityServerToBridgeWithVLANBonding(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3652:Change from Server to Bridge with 1 VLAN with Bonding
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
    
    def init(self):
        self.target_mode = 'bridge'
        self.reboot_required = False
        self.flow_test_required = False
        self.bonding_enabled = True

    def getOrigModeConfig(self):
        return ["no system bonding interface blan0"] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def switchMode(self):
        self.step.genStep("Switch appliance from Server to Bridge mode.")
        ip = self.tgs[0]['app_ip']
        nh = re.findall(r'.*\.', ip)[0] + '1'
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s" % (ip, nh))
        self.spsessions[0].execute("system bonding interface blan0 portlist lan0")
        self.spsessions[0].execute("write memory")
        self.reboot()

        self.changeVmNic(False)  # Switch to bridge mgmt label "VM Network"
        self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
        time.sleep(100)
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.spsessions[0].execute("interface bvi0.%s ip address %s /24 nexthop %s1" % (self.tb_para["SP10_VLANID"], self.tb_para['SP10_VLANIP'], re.findall(r'.*\.', self.tb_para['SP10_VLANIP'])[0]))

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("wr m", timeout=100)
        self.spsessions[0].execute("reboot noconfirm")
        self.spsessions[0].close()

    def test_PortFlexibilityServerToBridgeWithVLANBonding(self):
        self.systemVxoaPortFlexibilityTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            time.sleep(15)
            self.reboot()
            list(map(lambda x: x.close(), self.spsessions))
            self.restoreVmNetwork()
            time.sleep(100)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
