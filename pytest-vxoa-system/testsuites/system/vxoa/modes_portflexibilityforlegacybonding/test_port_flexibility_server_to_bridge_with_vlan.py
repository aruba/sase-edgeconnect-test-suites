import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase5,
    pytest.mark.port_flexibility1_2,
    pytest.mark.TestPortFlexibilityServerToBridgeWithVLAN,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityServerToBridgeWithVLAN(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3651:Change from Server to Bridge with 1 VLAN
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
        self.tgs_info = createSpecificTgInfos(["tga", "tgb", "tgj", "tgk"])  # This name is from Components section
    
    def init(self):
        self.target_mode = 'bridge'
        self.flow_test_required = True
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']],
                       [self.tb_para['SP10_VLANIP'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG10_DPIP'], self.tgs[1]['datapath_ip']]]

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def switchMode(self):
        self.step.genStep("Switch appliance from Server to Bridge mode.")
        ip = self.wanIPs[0][0]
        nh = re.findall(r'.*\.', ip)[0] + '1'
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s" % (ip, nh))
        self.spsessions[0].execute("write memory")

        self.reboot()
        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.spsessions[0].close()
        time.sleep(30)

        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.spsessions[0].execute("interface bvi0.%s ip address %s /24 nexthop %s1" % (self.tb_para["SP10_VLANID"], self.tb_para['SP10_VLANIP'], re.findall(r'.*\.', self.tb_para['SP10_VLANIP'])[0]))
        self.spsessions[0].execute("write memory")
        self.reboot_required = False

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("reboot noconfirm")
        self.spsessions[0].close()

    def test_PortFlexibilityServerToBridgeWithVLAN(self):
        self.systemVxoaPortFlexibilityTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
            if self.flow_test_required:
                list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
                resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            time.sleep(15)
            self.reboot()
            time.sleep(90)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
