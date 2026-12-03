import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase3,
    pytest.mark.port_flexibility1_2,
    pytest.mark.TestPortFlexibilityBridgeWithBondingToServer,
    pytest.mark.running_on_vxa_vxb
]
class TestPortFlexibilityBridgeWithBondingToServer(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3225:Change from Bridge with Bonding to Server
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'
    
    def init(self):
        self.target_mode = 'server'
        self.wanIPs = [[self.tgs[0]['app_ip'], self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']]]
        self.reboot_required = True
        self.vm_config_required = True

    def getOrigModeConfig(self):
        return ['system bonding disable'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system mode server' in x]
    
    def before(self):
        self.step.genStep("Pre-setup: Switch appliance to original mode - bridge with bonding.")
        ip = self.tgs[0]['app_ip']
        nh = re.findall(r'.*\.', ip)[0] + '1'
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s" % (ip, nh))
        self.spsessions[0].execute("system bonding enable")
        self.spsessions[0].execute("write memory")
        
        self.reboot()
        self.changeVmNic(False) # Switch to bridge mgmt label "VM Network"
        time.sleep(100)
        
        self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
        self.spsessions[0] = ApplianceSession(self.sps[0])
        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(sys_info['System Mode'], 'bridge')
        assert_equal(sys_info['Bonding Enabled'], 'yes')
        
    def switchMode(self):
        self.step.genStep("Switch appliance from Bridge with bonding to Server mode.")
        self.spsessions[0].execute("system bonding disable")
        self.spsessions[0].execute("system mode server")
        self.spsessions[0].execute("write memory")
        
        self.sps[0]['mgmt_addr'] = str(dict(ApMgmGlobals.getApplianceByIndex(self.spa))['mgmt_addr'])
    
    def configVmNetwork(self):
        self.changeVmNic(True) # Switch to server mgmt label "wan0-vxa"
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

    def test_PortFlexibilityBridgeWithBondingToServer(self):
        self.systemVxoaPortFlexibilityTemp()
