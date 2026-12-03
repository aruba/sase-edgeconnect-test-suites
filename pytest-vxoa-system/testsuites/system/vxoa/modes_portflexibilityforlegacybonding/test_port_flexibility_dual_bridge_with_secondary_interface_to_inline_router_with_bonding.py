import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase2,
    pytest.mark.port_flexibility2_2,
    pytest.mark.TestPortFlexibilityDualBridgeWithSecondaryInterfaceToInlineRouterWithBonding,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityDualBridgeWithSecondaryInterfaceToInlineRouterWithBonding(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3381:Change from Dual Bridge Secondary Interface to Inline Router with Bonding
    author: yizhang
    """
    def init_sps(self):
        self.spa = 'd'
        self.spb = 'c'
    
    def init(self):
        self.target_mode = 'router-inline'
        self.flow_test_required = False
        self.reboot_required = True
        self.bonding_enabled = True

    def getOrigModeConfig(self):
        return ['system bonding disable', 'no system router rtr1', 'no system router rtr2'] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x]
    
    def before(self):
        self.step.genStep("Pre-setup: change appliance to original mode - dual bridge with secondary interface.")
        bvi0_ip = self.tb_para['SP4_APPIP']
        bvi0_nh = self.tb_para['WANEM_DPIP6']
        bvi1_ip = self.tb_para['SP6_APPIP']
        bvi1_nh = self.tb_para['WANEM_DPIP7']
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s second-ip %s /24 second-nexthop %s" % (bvi0_ip, bvi0_nh, bvi1_ip, bvi1_nh))
        self.spsessions[0].execute("write memory")
        
        # Add secondary interface to bvi0
        tmp = bvi0_ip.split('.')
        bvi0_ip2 = "%s.%s.%s.%s" % (tmp[0], tmp[1], tmp[2], str(int(tmp[3])+1))
        tmp = bvi0_nh.split('.')
        bvi0_nh2 = "%s.%s.%s.%s" % (tmp[0], tmp[1], tmp[2], str(int(tmp[3])+1))
        self.spsessions[0].execute("interface bvi0:1 ip address %s /24 nexthop %s" % (bvi0_ip2, bvi0_nh2))
        
        # Add secondary interface to bvi1
        tmp = bvi1_ip.split('.')
        bvi1_ip2 = "%s.%s.%s.%s" % (tmp[0], tmp[1], tmp[2], str(int(tmp[3])+1))
        tmp = bvi1_nh.split('.')
        bvi1_nh2 = "%s.%s.%s.%s" % (tmp[0], tmp[1], tmp[2], str(int(tmp[3])+1))
        self.spsessions[0].execute("interface bvi1:1 ip address %s /24 nexthop %s" % (bvi1_ip2, bvi1_nh2))
        
        info = getSystemInfo(self.spsessions[0])
        assert_equal(info['System Mode'], 'bridge')
        info = self.spsessions[0].execute("show interfaces bvi0")
        assert_true(bvi0_ip in info)
        assert_true(bvi0_ip2 in info)
        info = self.spsessions[0].execute("show interfaces bvi1")
        assert_true(bvi1_ip in info)
        assert_true(bvi1_ip2 in info)
        
    def switchMode(self):
        self.step.genStep("Switch appliance from Dual Bridge with secondary interface to Inline-Router with bonding mode.")
        ip1 = re.findall(r'.*\.', self.tb_para['TG4_DPIP'])[0] + '10'
        ip2 = self.tb_para['SP4_APPIP']
        nh2 = self.tb_para['WANEM_DPIP6']
        self.spsessions[0].execute("system mode router")
        self.spsessions[0].execute("system router rtr1 create interface lan0 lan")
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0" % ip1)
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % ip1)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 0" % ip1)
        self.spsessions[0].execute("system router rtr2 create interface wan0 wan")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0" % (ip2, nh2))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % ip2)
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 4000" % ip2)
        self.spsessions[0].execute("system routing inline")
        self.spsessions[0].execute("system bonding enable")
        self.spsessions[0].execute("write memory")
    
    def test_PortFlexibilityDualBridgeWithSecondaryInterfaceToInlineRouterWithBonding(self):
        self.systemVxoaPortFlexibilityTemp()
