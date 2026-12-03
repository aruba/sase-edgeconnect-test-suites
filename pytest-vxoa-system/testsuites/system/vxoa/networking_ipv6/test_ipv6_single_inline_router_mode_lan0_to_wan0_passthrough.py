import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_single_inline_router_mode_lan0_to_wan0_passthrough
]
class TestIPV6SingleInlineLan0toWan0Passthrough(SystemVxoaDataIPv6Temp,TestCase):
    """
    vxoa-39120: Single Inline Router Mode - LAN0 to WAN0 - Pass-Through - IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxc1']
        self.tgs_name = ['tgc4', 'tgc1']
        self.wan_nh = self.tb_params['VR14-G2']
        self.lan_nh = self.tb_params['VR17-G1']
        self.wan_ips = [self.tb_params['vxc1-wan0-ip']]
        self.def_tunnel = 'nexthop_%s_wan0' % self.wan_nh
        self.cus_tunnel = genRandomChar('alphabet', 8)
        self.def_wan_routing = '%s (%s)' % (self.pass_through, self.def_tunnel)
        self.cus_wan_routing = '%s (%s)' % (self.cus_tunnel, self.def_tunnel)
        self.def_lan_routing = 'nexthop_%s_lan0' % self.lan_nh
        self.lan_sub = re.findall(r'.*::', self.tb_params['tgc4-eth1'])[0]
        self.wan_sub = re.findall(r'.*::', self.tb_params['tgc1-eth1'])[0]

    def test_ipv6_single_inline_router_mode_lan0_to_wan0_passthrough(self):
        self.systemVxoaIPv6PassthroughTemp()

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/64 nexthop %s" % (self.lan_sub, self.lan_nh))  # LAN side route
        self.spsessions[0].execute("subnet %s/64 nexthop %s" % (self.wan_sub, self.wan_nh))  # WAN side route

    def changeDeployment(self):
        self.step.genStep("Change to single inline router mode.")
        self.spsessions[0].execute('no system router rtr2')
        self.spsessions[0].execute('no system router rtr4')
        output = self.spsessions[0].execute('show system')
        assert_true('lan1' not in output)
        assert_true('wan1' not in output)

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = [x for x in self.sps[0]['init_script'].splitlines() if 'rtr2' in x or 'rtr4' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)