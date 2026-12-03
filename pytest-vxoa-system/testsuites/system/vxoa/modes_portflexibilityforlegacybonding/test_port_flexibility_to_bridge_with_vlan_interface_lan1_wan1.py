import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase6,
    pytest.mark.port_flexibility2_3,
    pytest.mark.TestPortFlexibilityBridgeWithVlanInterfaceLan1Wan1,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityBridgeWithVlanInterfaceLan1Wan1(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3702:Change to Bridge with VLAN Interface LAN1-LAN-if, WAN1-WAN-if
    author: xtu
    """
    def init_sps(self):
        self.spa = 'c'
        self.spb = 'd'
    
    def init(self):
        self.target_mode = 'bridge'
        self.ip = self.tb_para['SP5_APPIP']
        self.nh = re.findall(r'.*\.', self.ip)[0] + '1'
        self.vid = self.tb_para['SP5_VLANID']
        self.vip = self.tb_para['SP5_VLANIP']
        self.vnh = re.findall(r'.*\.', self.vip)[0] + '1'
        self.wanIPs = [[self.ip, self.tgs[1]['app_ip']], [self.vip, self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG5_DPIP'], self.tgs[1]['datapath_ip']]]
        self.reboot_required = True

    def getOrigModeConfig(self):
        return ['no interface bvi0.%s' % self.vid, 'no interface bvi0', 'no interface bvi1', 'no interface bvi2'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']

    def switchMode(self):
        self.step.genStep("Switch appliance to Bridge with VLAN Interface - LAN1-LAN-if, WAN1-WAN-if mode.")
        self.spsessions[0].execute("no interface bvi0")
        self.spsessions[0].execute("no interface bvi1")
        self.spsessions[0].execute("no interface bvi2")
        self.reboot()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.step.genStep("Verify Port list CLI command")
        self.spsessions[0].execute("interface bvi0 ip address %s /24 nexthop %s portlist lan1,wan1" % (self.ip, self.nh))
        time.sleep(10)
        self.spsessions[0].execute("system mode bridge bvi0 inbound-max-bw 0")
        self.spsessions[0].execute("system mode bridge bvi0 outbound-max-bw 2000")
        self.spsessions[0].execute("interface bvi0.%s ip address %s /24 nexthop %s" % (self.vid, self.vip, self.vnh))
        self.spsessions[0].execute("interface bvi0.%s inbound-max-bw 0" % self.vid)
        self.spsessions[0].execute("interface bvi0.%s outbound-max-bw 2000" % self.vid)
        self.spsessions[0].execute("write memory")

    def after(self):
        self.step.genStep("Verify the interfaces are displayed via the CLI")
        sys_info = getSystemInfo(self.spsessions[0])
        assert_true(self.ip in sys_info['IP Address (bvi0)'])
        self.step.genStep("Verify the routing table is not corrupted after a mode or interface is added")
        response = self.spsessions[0].execute("show ip route")
        assert_true("bvi0" in response)
        response = response.split('\n')
        for item in response:
            if("bvi0" in item):
                assert_true(self.nh in item)
                break
            else:
                continue

    def test_PortFlexibilityBridgeWithVlanInterfaceLan1Wan1(self):
        self.systemVxoaPortFlexibilityTemp()
