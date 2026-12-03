import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase6,
    pytest.mark.port_flexibility2_3,
    pytest.mark.TestPortFlexibilityDualBridgeWithVlanLan0lan2Wan0wan2,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityDualBridgeWithVlanLan0lan2Wan0wan2(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3713:Change to Dual Bridge with VLAN Interface LAN0,LAN2-LAN-if, WAN0,WAN2-WAN-if
    author: xtu
    """
    def init_sps(self):
        self.spa = 'c'
        self.spb = 'd'
    
    def init(self):
        self.target_mode = 'bridge'
        self.ip1 = self.tb_para['SP3_APPIP']
        self.nh1 = re.findall(r'.*\.', self.ip1)[0] + '1'
        self.ip2 = self.tb_para['SP13_APPIP']
        self.nh2 = re.findall(r'.*\.', self.ip2)[0] + '1'
        self.vid1 = self.tb_para['SP3_VLANID']
        self.vip1 = self.tb_para['SP3_VLANIP']
        self.vnh1 = re.findall(r'.*\.', self.vip1)[0] + '1'
        self.vid2 = self.tb_para['SP7_VLANID']
        self.vip2 = self.tb_para['SP7_VLANIP']
        self.vnh2 = re.findall(r'.*\.', self.vip2)[0] + '1'
        self.wanIPs = [[self.ip1, self.tgs[1]['app_ip']],[self.ip2, self.tgs[1]['app_ip']],[self.vip1, self.tgs[1]['app_ip']],[self.vip2, self.tgs[1]['app_ip']]]
        self.tgdpIPs = [[self.tb_para['TG3_DPIP'], self.tgs[1]['datapath_ip']],[self.tb_para['TG13_DPIP'], self.tgs[1]['datapath_ip']]]
        self.reboot_required = True

    def getOrigModeConfig(self):
        return ['no interface bvi0.%s' % self.vid1, 'no interface bvi1.%s' % self.vid2, 'no interface bvi0', 'no interface bvi1', 'no interface bvi2'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']

    def switchMode(self):
        self.step.genStep("Switch appliance to Dual Bridge with VLAN Interface LAN0,LAN2-LAN-if, WAN0,WAN2-WAN-if mode.")
        self.spsessions[0].execute("no interface bvi0")
        self.spsessions[0].execute("no interface bvi1")
        self.spsessions[0].execute("no interface bvi2")
        self.step.genStep("Verify Port list CLI command")
        self.spsessions[0].execute("interface bvi0 ip address %s /24 nexthop %s portlist lan0,wan0" % (self.ip1, self.nh1))
        time.sleep(10)
        self.spsessions[0].execute("system mode bridge bvi0 inbound-max-bw 0")
        self.spsessions[0].execute("system mode bridge bvi0 outbound-max-bw 1000")
        self.spsessions[0].execute("interface bvi0.%s ip address %s /24 nexthop %s" % (self.vid1, self.vip1, self.vnh1))
        self.spsessions[0].execute("interface bvi0.%s inbound-max-bw 0" % self.vid1)
        self.spsessions[0].execute("interface bvi0.%s outbound-max-bw 1000" % self.vid1)
        self.spsessions[0].execute("interface bvi1 ip address %s /24 nexthop %s portlist lan2,wan2" % (self.ip2, self.nh2))
        time.sleep(10)
        self.spsessions[0].execute("system mode bridge bvi1 inbound-max-bw 0")
        self.spsessions[0].execute("system mode bridge bvi1 outbound-max-bw 1000")
        self.spsessions[0].execute("interface bvi1.%s ip address %s /24 nexthop %s" % (self.vid2, self.vip2, self.vnh2))
        self.spsessions[0].execute("interface bvi1.%s inbound-max-bw 0" % self.vid2)
        self.spsessions[0].execute("interface bvi1.%s outbound-max-bw 1000" % self.vid2)
        self.spsessions[0].execute("write memory")

    def after(self):
        self.step.genStep("Verify the interfaces are displayed via the CLI")
        sys_info = getSystemInfo(self.spsessions[0])
        assert_true(self.ip1 in sys_info['IP Address (bvi0)'])
        assert_true(self.ip2 in sys_info['IP Address (bvi1)'])
        self.step.genStep("Verify the routing table is not corrupted after a mode or interface is added")
        response = self.spsessions[0].execute("show ip route")
        assert_true("bvi0" in response)
        response = response.split('\n')
        for item in response:
            if("bvi0" in item):
                assert_true(self.nh1 in item)
                break
            else:
                continue

    def test_PortFlexibilityDualBridgeWithVlanLan0lan2Wan0wan2(self):
        self.systemVxoaPortFlexibilityTemp()
