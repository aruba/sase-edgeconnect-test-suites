import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_single_inline_router_arp_disconnect_wan0_nexthop_additional_wanside_static_route
]
class TestIPV6SingleInlineRouterArpDisconnectWan0NexthopAdditionalWanSideStaticRoute(SystemVxoaDataIPv6Temp, TestCase):
    """
    vxoa-39114: Verify Arp table - Single Inline Router Mode - Additional Wan Side Static route,
               Disconnect WAN0 interface-IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxc1']
        self.nexthop = self.tb_params['VR26-G2']
        self.wan_nh = self.tb_params['VR14-G2']
        self.interface = 'eth1'
        self.vrs_name = ['VR26']

    def test_ipv6_single_inline_router_arp_disconnect_wan0_nexthop_additional_wanside_static_route(self):
        self.systemVxoaIPv6ArpDisconnectTemp()

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet ::/0 nexthop %s dir from-lan" % self.nexthop)
        self.spsessions[0].execute("subnet ::/0 nexthop %s metric 1" % self.nexthop)
        time.sleep(10)

    def changeDeployment(self):
        self.step.genStep("Change to single inline router mode.")
        self.spsessions[0].execute('no system router rtr2')
        self.spsessions[0].execute('no system router rtr4')
        output = self.spsessions[0].execute('show system')
        assert_true('lan1' not in output)
        assert_true('wan1' not in output)

    def restore(self):
        self.adminDownVRInterface(self.vrs[0]['vr_sess'], self.nexthop, down=False)

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = [x for x in self.sps[0]['init_script'].splitlines() if 'rtr2' in x or 'rtr4' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)