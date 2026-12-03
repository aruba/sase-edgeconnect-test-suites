import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_data_ipv6,
    pytest.mark.networking_ipv6,
    pytest.mark.test_ipv6_dual_inline_router_mode_lan0_to_wan0_passthrough_lan1_to_wan1_passthrough
]
class TestIPV6DualInlineRouterLan0toWan0PassthroughLan1toWan1Passthrough(SystemVxoaDataIPv6Temp, TestCase):
    """
    VXOA-39167: Dual Inline Router Mode - LAN0 to WAN0 - Pass-Through,LAN1 to WAN1 - Pass-Through- IPv6
    author: Roxanne
    """

    def init(self):
        self.sps_name = ['vxc1']
        self.tgs_name = ['tgc4', 'tgc1', 'tgc5', 'tgc2']
        self.pass_through = [self.pass_through, self.pass_through]
        self.wan_nh = [self.tb_params['VR14-G2'], self.tb_params['VR15-G2']]
        self.lan_nh = [self.tb_params['VR17-G1'], self.tb_params['VR18-G1']]
        self.wan_ips = [self.tb_params['vxc1-wan0-ip'], self.tb_params['vxc1-wan1-ip']]
        self.def_tunnel = ['nexthop_%s_wan0' % self.wan_nh[0], 'nexthop_%s_wan1' % self.wan_nh[1]]
        self.cus_tunnel = [genRandomChar('alphabet', 8), genRandomChar('alphabet', 8)]
        self.def_wan_routing = ['%s (%s)' % (self.pass_through[0], self.def_tunnel[0]), '%s (%s)' % (self.pass_through[1], self.def_tunnel[1])]
        self.cus_wan_routing = ['%s (%s)' % (self.cus_tunnel[0], self.def_tunnel[0]), '%s (%s)' % (self.cus_tunnel[1], self.def_tunnel[1])]
        self.def_lan_routing = ['nexthop_%s_lan0' % self.lan_nh[0], 'nexthop_%s_lan1' % self.lan_nh[1]]
        self.def_priority = [self.def_priority, self.def_priority]
        self.priority = ['10', '20']
        self.lan_sub = [re.findall(r'.*::', self.tb_params['tgc4-eth1'])[0], re.findall(r'.*::', self.tb_params['tgc5-eth1'])[0]]
        self.wan_sub = [re.findall(r'.*::', self.tb_params['tgc1-eth1'])[0], re.findall(r'.*::', self.tb_params['tgc2-eth1'])[0]]

    def test_ipv6_dual_inline_router_mode_lan0_to_wan0_passthrough_lan1_to_wan1_passthrough(self):
        self.systemVxoaIPv6PassthroughTemp()

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/64 nexthop %s" % (self.lan_sub[0], self.lan_nh[0])) #LAN0 side route
        self.spsessions[0].execute("subnet %s/64 nexthop %s" % (self.wan_sub[0], self.wan_nh[0])) #WAN0 side route
        self.spsessions[0].execute("subnet %s/64 nexthop %s" % (self.lan_sub[1], self.lan_nh[1])) #LAN1 side route
        self.spsessions[0].execute("subnet %s/64 nexthop %s" % (self.wan_sub[1], self.wan_nh[1])) #WAN1 side route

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
            flag = False
            for j in range(20):
                assert_true(self.verifyFlowsCount(1, tg[0]['datapath_ip'], tg[1]['datapath_ip']))
                details = \
                self.getFlowDetailRest(tg[0]['datapath_ip'], tg[1]['datapath_ip'], '0', self.sps[0])['General']['Route']
                self.step.genStep("Verify flow is transmitted via tunnel %s." % (exp_tx_action[i]))
                self.step.genInfo("Verify flow details-Priority in Map: Actual: %s, Expected: %s." % (
                details['Priority in Map'], exp_priority[i]))
                assert_equal(details['Priority in Map'], exp_priority[i])
                self.step.genInfo("Verify flow details-Configured Tx Action: Actual: %s, Expected: %s." % (
                details['Configured Tx Action'], exp_tx_action[i]))
                assert_equal(details['Configured Tx Action'], exp_tx_action[i])
                self.step.genInfo("Verify flow details-Tx Action: Actual: %s, Expected: %s." % (
                details['Tx Action'], exp_tx_action[i]))
                assert_equal(details['Tx Action'], exp_tx_action[i])
                self.step.genInfo("Verify flow details-WAN routing: Actual: %s, Expected: %s." % (
                details['WAN routing'], exp_wan_routing[i]))

                if exp_wan_routing[i] not in re.sub(r'-\w{0,2}\d+\w*', '', details['WAN routing']):
                    time.sleep(5)
                    self.step.genInfo("-------loop %s--------" % (j + 1))
                    continue

                self.step.genInfo("Verify flow details-LAN routing: Actual: %s, Expected: %s." % (
                details['LAN routing'], exp_lan_routing[i]))
                if exp_lan_routing[i] not in re.sub(r'-\w{0,2}\d+\w*', '', details['LAN routing']):
                    time.sleep(5)
                    self.step.genInfo("-------loop %s--------" % (j + 1))
                    continue
                else:
                    flag = True
                    break

            assert_true(flag)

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