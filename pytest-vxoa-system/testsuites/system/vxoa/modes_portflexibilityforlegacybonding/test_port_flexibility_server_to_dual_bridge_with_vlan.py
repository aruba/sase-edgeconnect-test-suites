import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase5,
    pytest.mark.TestPortFlexibilityServerToDualBridgeWithVLAN,
    pytest.mark.running_on_vxa_vxb,
    pytest.mark.skip()
]
class TestPortFlexibilityServerToDualBridgeWithVLAN(SystemVxoaPortFlexibilityTemp, TestCase):
    """
     vxoa-3655:Change from Server to Dual Bridge 1 VLAN
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
    
    def init(self):
        self.target_mode = 'bridge'
        self.flow_test_required = True
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']],
                       [self.tb_para['SP11_APPIP'], self.tgs[1]['app_ip']],
                       [self.tb_para['SP10_VLANIP'], self.tgs[1]['app_ip']]]
        #tga-tgb, tga2-tgb
        self.tgdpIPs = [[self.tb_para['TG10_DPIP'], self.tgs[1]['datapath_ip']], [self.tb_para['TG11_DPIP'], self.tgs[1]['datapath_ip']]]

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def switchMode(self):
        self.step.genStep("Switch appliance from Server to Dual Bridge mode.")
        ip = self.wanIPs[0][0]
        nh = re.findall(r'.*\.', ip)[0] + '1'
        ip1 = self.wanIPs[1][0]
        nh1 = re.findall(r'.*\.', ip1)[0] + '1'
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s second-ip %s /24 second-nexthop %s" % (ip, nh, ip1, nh1))
        self.spsessions[0].execute("write memory")

        self.reboot()
        self.changeVmNic(False)  # Switch to bridge mgmt label "VM Network"
        self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.spsessions[0].close()
        time.sleep(100)

        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.spsessions[0].execute("interface bvi0.%s ip address %s /24 nexthop %s1" % (self.tb_para["SP10_VLANID"], self.tb_para['SP10_VLANIP'], re.findall(r'.*\.', self.tb_para['SP10_VLANIP'])[0]))

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()

    def test_PortFlexibilityServerToDualBridgeWithVLAN(self):
        self.systemVxoaPortFlexibilityTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            clearAllTgInfos(self.tgs_info)
            if self.flow_test_required:
                list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
                resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            time.sleep(15)
            self.reboot()
            list(map(lambda x: x.close(), self.spsessions))
            self.restoreVmNetwork()
            time.sleep(100)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
