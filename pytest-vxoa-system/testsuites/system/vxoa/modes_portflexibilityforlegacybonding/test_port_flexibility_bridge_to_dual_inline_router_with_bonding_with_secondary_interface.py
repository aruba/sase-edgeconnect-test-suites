import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_modes,
    pytest.mark.modes_portflexibilityforlegacybonding_phase2,
    pytest.mark.port_flexibility2_2,
    pytest.mark.TestPortFlexibilityBridgeToDualInlineRouterWithBondingWithSecondaryInterface,
    pytest.mark.running_on_vxc_vxd
]
class TestPortFlexibilityBridgeToDualInlineRouterWithBondingWithSecondaryInterface(SystemVxoaPortFlexibilityTemp, TestCase):
    """
    vxoa-3380:Change from Bridge to Dual Inline Router with Bonding with Secondary Interface
    author: ytan
    """
    def init_sps(self):
        self.spa = 'c'
        self.spb = 'd'
    
    def init(self):
        self.target_mode = 'router-inline'
        self.newLan0IP = self.drive_data['bridge_to_inlinerouter_lan0_ip'][0]
        self.newLan1IP = self.drive_data['bridge_to_inlinerouter_lan1_ip'][0]
        self.flow_test_required = False
        self.reboot_required = True
        self.bonding_enabled = True
        self.verify_ip_table = True

    def getOrigModeConfig(self):
        return ["system bonding disable", "no system router rtr1", "no system router rtr2", "no system router rtr3", "no system router rtr4"] + [x for x in self.sps[0]['init_script'].split('\r\n') if 'bridge' in x] + ['bridge propagate-linkdown disable']
    
    def before(self):
        self.step.genStep("Pre-setup: change appliance to original mode - bridge.")
        ip = self.tb_para['SP3_APPIP']
        nexthop = re.findall(r'.*\.', ip)[0] + '1'
        self.spsessions[0].execute("system mode bridge ip %s /24 nexthop %s" % (ip, nexthop))
        self.spsessions[0].execute("write memory")
    
    def switchMode(self):
        self.step.genStep("Switch appliance from Bridge to Dual Inline-Router mode with bonding with secondary interface.")
        self.spsessions[0].execute("system router rtr1 create interface lan0 lan")
        self.spsessions[0].execute("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s inbound-max-bw 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr1 ip %s outbound-max-bw 0" % self.newLan0IP)
        self.spsessions[0].execute("system router rtr2 create interface wan0 wan")
        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0" % (self.tb_para['SP3_APPIP'], self.tb_para['WANEM_DPIP4']))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0" % self.tb_para['SP3_APPIP'])
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 4000" % self.tb_para['SP3_APPIP'])

        self.spsessions[0].execute("system router rtr3 create interface lan1 lan")
        self.spsessions[0].execute("system router rtr3 ip %s /24 nexthop 0.0.0.0 vlan 0" % self.newLan1IP)
        self.spsessions[0].execute("system router rtr3 ip %s inbound-max-bw 0" % self.newLan1IP)
        self.spsessions[0].execute("system router rtr3 ip %s outbound-max-bw 0" % self.newLan1IP)
        self.spsessions[0].execute("system router rtr4 create interface wan1 wan")
        self.spsessions[0].execute("system router rtr4 ip %s /24 nexthop %s vlan 0" % (self.tb_para['SP5_APPIP'], self.tb_para['WANEM_DPIP5']))
        self.spsessions[0].execute("system router rtr4 ip %s inbound-max-bw 0" % self.tb_para['SP5_APPIP'])
        self.spsessions[0].execute("system router rtr4 ip %s outbound-max-bw 4000" % self.tb_para['SP5_APPIP'])
        self.spsessions[0].execute("system routing inline")
        self.spsessions[0].execute("system bonding enable")

        ip1 = self.tb_para['SP3_APPIP']
        secondary_ip1 = re.findall(r'.*\.', ip1)[0] + str(int(re.split(r'\.',ip1)[3].strip()) + 1)
        secondary_gateway1 = re.findall(r'.*\.', ip1)[0] + '254'

        self.spsessions[0].execute("system router rtr2 ip %s /24 nexthop %s vlan 0"%(secondary_ip1, secondary_gateway1))
        self.spsessions[0].execute("system router rtr2 ip %s inbound-max-bw 0"%secondary_ip1)
        self.spsessions[0].execute("system router rtr2 ip %s outbound-max-bw 4000"%secondary_ip1)

        ip2 = self.tb_para['SP5_APPIP']
        secondary_ip2 = re.findall(r'.*\.', ip2)[0] + str(int(re.split(r'\.',ip2)[3].strip()) + 1)
        secondary_gateway2 = re.findall(r'.*\.', ip2)[0] + '254'

        self.spsessions[0].execute("system router rtr4 ip %s /24 nexthop %s vlan 0"%(secondary_ip2, secondary_gateway2))
        self.spsessions[0].execute("system router rtr4 ip %s inbound-max-bw 0"%secondary_ip2)
        self.spsessions[0].execute("system router rtr4 ip %s outbound-max-bw 4000"%secondary_ip2)

        self.spsessions[0].execute("write memory")

        info = self.spsessions[0].execute("show interfaces wan0")
        assert_true(ip1 in info)
        assert_true(secondary_ip1 in info)

        info = self.spsessions[0].execute("show interfaces wan1")
        assert_true(ip2 in info)
        assert_true(secondary_ip2 in info)


    def test_PortFlexibilityBridgeToDualInlineRouterWithBondingWithSecondaryInterface(self):
        self.systemVxoaPortFlexibilityTemp()
