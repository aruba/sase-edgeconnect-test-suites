import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase5,
    pytest.mark.port_flexibility1_1,
    pytest.mark.TestPortFlexibilityBridgeVLANToServer,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityBridgeVLANToServer(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3668:Change from Bridge with 1 VLAN to Server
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
        self.sp_version = getApplianceVersion(self.spsessions[0])

    def getOrigModeConfig(self):
        return [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]

    def before(self):
        self.step.genStep("Pre-setup: change appliance to original mode - bridge with vlan.")
        ip = self.wanIPs[0][0]
        nexthop = re.findall(r'.*\.', ip)[0] + '1'
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s" % (ip, nexthop))
        self.spsessions[0].execute("write memory")

        nexthop = re.findall(r'.*\.', self.tb_para['SP10_VLANIP'])[0] + '1'
        self.spsessions[0].execute("interface bvi0.%s ip address %s /24 nexthop %s" % (self.tb_para['SP10_VLANID'], self.tb_para['SP10_VLANIP'], nexthop))
        self.spsessions[0].execute("write memory")

        if self.sp_version.startswith('8.0'):
            self.reboot_required = True
            self.vm_config_required = True
            self.reboot()
            self.changeVmNic(False)  # Switch to bridge mgmt label "VM Network"

            self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
            self.spsessions[0] = ApplianceSession(self.sps[0])

        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'bridge')
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Bridge to Server mode.")
        self.spsessions[0].execute("system mode server")
        self.spsessions[0].execute("system mode server inbound-max-bw 0")
        self.spsessions[0].execute("system mode server outbound-max-bw 4000")
        self.spsessions[0].execute("write memory")

        if self.sp_version.startswith('8.0'):
            self.sps[0]['mgmt_addr'] = str(dict(ApMgmGlobals.getApplianceByIndex(self.spa))['mgmt_addr'])
        else:
            self.reboot()
            session.waitForAppliancesToReboot([self.spsessions[0]])
            time.sleep(10)
            self.spsessions[0].close()
            self.spsessions[0] = ApplianceSession(self.sps[0])

        self.reboot_required = False

    def configVmNetwork(self):
        self.changeVmNic(True)
        time.sleep(100)

    def configTgNetwork(self):
        self.tgs_info[0]['tgsess'].execute("ifdown eth1; sleep 5; ifup eth1")
        time.sleep(10)
        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1; ifdown eth1:2")

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot")
        self.spsessions[0].close()

    def test_PortFlexibilityBridgeVLANToServer(self):
        self.systemVxoaPortFlexibilityTemp()
