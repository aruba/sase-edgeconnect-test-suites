import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_bridge_lan0_to_wan0_passthrough_lan1_to_wan1_passthrough
]
class TestIPV6DualBridgeLan0toWan0PassthroughLan1toWan1Passthrough(SystemVxoaDataIPv6Temp, TestCase):
    """
    VXOA-38979: Dual Brige - LAN0 to WAN0 - Pass-Through,LAN1 to WAN1 - Pass-Through- IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxb1']
        self.tgs_name = ['tgb4', 'tgb1', 'tgb5', 'tgb2']
        self.pass_through = [self.pass_through, self.pass_through]
        self.wan_nh = [self.tb_params['VR8-G2'], self.tb_params['VR9-G2']]
        self.wan_ips = [self.tb_params['vxb1-bvi0-ip'], self.tb_params['vxb1-bvi1-ip']]
        self.def_tunnel = ['nexthop_%s_bvi0' % self.wan_nh[0], 'nexthop_%s_bvi1' % self.wan_nh[1]]
        self.cus_tunnel = [genRandomChar('alphabet', 8), genRandomChar('alphabet', 8)]
        self.def_wan_routing = ['pass-through', 'pass-through']
        self.def_lan_routing = [self.bridge, self.bridge]
        self.def_priority = [self.def_priority, self.def_priority]
        self.priority = ['10', '20']
        self.cus_wan_routing = [self.cus_tunnel[0],self.cus_tunnel[1]]

    def test_ipv6_dual_bridge_lan0_to_wan0_passthrough_lan1_to_wan1_passthrough(self):
        self.systemVxoaIPv6PassthroughTemp()

    def sendTraffic(self):
        self.step.genStep("Send ping traffic.")
        self.tgs[0]['tgsess'].execute('nohup ping6 %s &' % self.tgs[1]['datapath_ip'])
        self.tgs[2]['tgsess'].execute('nohup ping6 %s &' % self.tgs[3]['datapath_ip'])
        time.sleep(3)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tgs[0]['tgsess'].execute('killall -9 ping6')
        self.tgs[2]['tgsess'].execute('killall -9 ping6')
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))

    def verifyFlowEmpty(self):
        assert_true(self.verifyFlowsCount(0, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
        assert_true(self.verifyFlowsCount(0, self.tgs[2]['datapath_ip'], self.tgs[3]['datapath_ip']))

    def verifyFlowRouting(self, exp_tx_action, exp_wan_routing, exp_lan_routing, exp_priority):
        tgs = [[self.tgs[0], self.tgs[1]], [self.tgs[2], self.tgs[3]]]
        for i, tg in enumerate(tgs):
            assert_true(self.verifyFlowsCount(1, tg[0]['datapath_ip'], tg[1]['datapath_ip']))
            details = self.getFlowDetailRest(tg[0]['datapath_ip'], tg[1]['datapath_ip'], '0', self.sps[0])['General'][
                'Route']
            self.step.genStep("Verify flow is transmitted via tunnel %s." % (exp_tx_action[i]))
            self.step.genInfo("Verify flow details-Priority in Map: Actual: %s, Expected: %s." % (
            details['Priority in Map'], exp_priority[i]))
            assert_equal(details['Priority in Map'], exp_priority[i])
            self.step.genInfo("Verify flow details-Configured Tx Action: Actual: %s, Expected: %s." % (
            details['Configured Tx Action'], exp_tx_action[i]))
            assert_equal(details['Configured Tx Action'], exp_tx_action[i])
            self.step.genInfo(
                "Verify flow details-Tx Action: Actual: %s, Expected: %s." % (details['Tx Action'], exp_tx_action[i]))
            assert_equal(details['Tx Action'], exp_tx_action[i])
            self.step.genInfo("Verify flow details-WAN routing: Actual: %s, Expected: %s." % (
            details['WAN routing'], exp_wan_routing[i]))
            assert_true(exp_wan_routing[i] in details['WAN routing'])
            self.step.genInfo("Verify flow details-LAN routing: Actual: %s, Expected: %s." % (
            details['LAN routing'], exp_lan_routing[i]))
            assert_true(exp_lan_routing[i] in details['LAN routing'])

    def createTunnel(self):
        for i, tunnel in enumerate(self.cus_tunnel):
            self.step.genStep("Create a pass-through tunnel with ip %s." % self.wan_ips[i])
            self.spsessions[0].execute(
                "interface tunnel %s create %s :: 32 auto no_encap" % (tunnel, self.wan_ips[i]))
            self.spsessions[0].execute("interface tunnel %s admin up" % tunnel)
            assert_true(self.verifyTunnelUp(tunnel))

    def createRoutePolicy(self):
        tgs = [[self.tgs[0], self.tgs[1]], [self.tgs[2], self.tgs[3]]]
        for i, tg in enumerate(tgs):
            src_sub = re.findall(r'.*::', tg[0]['datapath_ip'])[0]
            dst_sub = re.findall(r'.*::', tg[1]['datapath_ip'])[0]
            self.step.genStep(
                "Create route policy and set Destination with the user added tunnel %s." % self.cus_tunnel[i])
            self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/64,dst_ip:%s/64" % (
                self.priority[i], src_sub, dst_sub))
            self.spsessions[0].execute(
                "route-map map1 %s set tunnel %s if-down pass-through" % (self.priority[i], self.cus_tunnel[i]))