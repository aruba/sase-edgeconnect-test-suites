import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_usr,
    pytest.mark.networking_userspacerouting_common,
    pytest.mark.test_user_space_routing_dual_inline_router_lan0_to_wan0_passthrough_lan1_to_wan1_passthrough
]
class TestUserSpaceRoutingDualInlineRouterLan0ToWan0PassthroughLan1ToWan1Passthrough(SystemVxoaUserSpaceRoutingTemp, TestCase):
    """
    VXOA-34429: USR-TC-2012: Dual Inline Router Mode - LAN0 to WAN0 - Pass-through, LAN1 to WAN1- Pass-through
    author: yizhang
    """

    def init(self):
        self.sps_name = ['vxc1']
        self.tgs_name = ['tgc4', 'tgc1', 'tgc5', 'tgc2']
        self.pass_through = [self.pass_through, self.pass_through]
        self.wan_nh = [self.tb_params['VR14-G2'], self.tb_params['VR15-G2']]
        self.lan_nh = [self.tb_params['VR17-G1'], self.tb_params['VR18-G1']]
        self.wan_ips = [self.tb_params['vxc1-wan0-ip'], self.tb_params['vxc1-wan1-ip']]
        self.def_tunnel = ['nexthop_%s_wan0' % self.wan_nh[0], 'nexthop_%s_wan1' % self.wan_nh[1]]
        self.cus_tunnel = ['pt_tunnel_%s_%s' % (self.sps_name[0], self.wan_ips[0]), 'pt_tunnel_%s_%s' % (self.sps_name[0], self.wan_ips[1])]
        self.def_wan_routing = ['%s (%s)' % (self.pass_through[0], self.def_tunnel[0]), '%s (%s)' % (self.pass_through[1], self.def_tunnel[1])]
        self.cus_wan_routing = ['%s (%s)' % (self.cus_tunnel[0], self.def_tunnel[0]), '%s (%s)' % (self.cus_tunnel[1], self.def_tunnel[1])]
        self.def_lan_routing = ['nexthop_%s_lan0' % self.lan_nh[0], 'nexthop_%s_lan1' % self.lan_nh[1]]
        self.def_priority = [self.def_priority, self.def_priority]
        self.priority = ['10', '20']

    def test_UserSpaceRoutingDualInlineRouterLan0ToWan0PassthroughLan1ToWan1Passthrough(self):
        # Test LAN0 to WAN0, LAN1 to WAN1 at the same time
        self.systemVxoaUserSpaceRoutingPassthroughTemp()

    def addSubnets(self):
        self.step.genStep("Add subnets.")
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[0]['datapath_ip'], self.lan_nh[0])) #LAN0 side route
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[1]['datapath_ip'], self.wan_nh[0])) #WAN0 side route
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[2]['datapath_ip'], self.lan_nh[1])) #LAN1 side route
        self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.tgs[3]['datapath_ip'], self.wan_nh[1])) #WAN1 side route

    def sendTraffic(self):
        self.step.genStep("Send ping traffic.")
        pinging(self.tgs[0], self.tgs[1])
        pinging(self.tgs[2], self.tgs[3])
        time.sleep(3)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[2])
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))

    def verifyFlowEmpty(self):
        assert_true(self.verifyFlowsCount(0, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
        assert_true(self.verifyFlowsCount(0, self.tgs[2]['datapath_ip'], self.tgs[3]['datapath_ip']))

    def verifyFlowRouting(self, exp_tx_action, exp_wan_routing, exp_lan_routing, exp_priority):
        tgs = [[self.tgs[0], self.tgs[1]], [self.tgs[2], self.tgs[3]]]
        for i, tg in enumerate(tgs):
            exp_lan_routing_temp = exp_lan_routing[i]
            exp_wan_routing_temp = exp_wan_routing[i]
            pass_through= self.pass_through[i]
            if self.beyond_9200 and exp_lan_routing_temp:
                # This to handle nexthop_<redacted-ip>_bvi0.71 --> <redacted-ip>,bvi0.71
                if len(exp_lan_routing_temp.split("_")) > 1:
                    temp = exp_lan_routing_temp.split("_")
                    exp_lan_routing_temp = temp[1] + "," + temp[2]

            if exp_wan_routing_temp:
                exp_wan_routing_1 = None
                if len(exp_wan_routing_temp.split(" ")) > 1:
                    temp = exp_wan_routing_temp.split(" ")
                    if self.bridge in exp_wan_routing_temp and pass_through in exp_wan_routing_temp:
                        logger.info("Bridge and Passthrough case No Change required")

                    elif pass_through in temp[0] and len(temp[1].split("_")) > 1:
                        temp1 = temp[1].split("_")
                        exp_wan_routing_1 = temp[0] + " (" + temp1[1] + "," + temp1[2]
                    else:
                        exp_wan_routing_1 = temp[0]
            assert_true(self.verifyFlowsCount(1, tg[0]['datapath_ip'], tg[1]['datapath_ip']))
            flag = False
            for j in range(20):
                details = \
                self.getFlowDetailRest(tg[0]['datapath_ip'], tg[1]['datapath_ip'], '0', self.sps[0])['General']['Route']
                self.step.genStep("Verify flow is transmitted via tunnel %s." % (exp_tx_action[i]))
                pri_key = "Priority in Map" if "Priority in Map" in details else "Priority in Map (ACL)"
                self.step.genInfo(
                    "Verify flow details-%s: Actual: %s, Expected: %s." % (pri_key, details[pri_key], exp_priority[i]))
                assert_equal(details[pri_key], exp_priority[i])
                self.step.genInfo("Verify flow details-Configured Tx Action: Actual: %s, Expected: %s." % (
                details['Configured Tx Action'], exp_tx_action[i]))
                assert_equal(details['Configured Tx Action'], exp_tx_action[i])
                self.step.genInfo("Verify flow details-Tx Action: Actual: %s, Expected: %s." % (
                details['Tx Action'], exp_tx_action[i]))
                assert_true(details['Tx Action'] in exp_tx_action[i])
                self.step.genInfo("Verify flow details-WAN routing: Actual: %s, Expected: %s or %s." % (
                details['WAN routing'], exp_wan_routing_temp,exp_wan_routing_1))
                if exp_wan_routing_temp not in re.sub(r'-\w{0,2}\d+\w*', '',
                                                 details['WAN routing']) and exp_wan_routing_1 not in re.sub(
                        r'-\w{0,2}\d+\w*', '', details['WAN routing'] if exp_wan_routing_1 else 1):
                    time.sleep(5)
                    self.step.genInfo("-------loop %s--------" % (j + 1))
                    continue

                self.step.genInfo("Verify flow details-LAN routing: Actual: %s, Expected: %s." % (
                details['LAN routing'], exp_lan_routing_temp))

                assert_equal(re.sub(r'-\w*', '', details['LAN routing']), exp_lan_routing_temp)
                if exp_lan_routing_temp not in re.sub(r'-\w{0,2}\d+\w*', '', details['LAN routing']):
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
            self.spsessions[0].execute(("interface tunnel %s create %s 0.0.0.0 32 auto no_encap") % (tunnel, self.wan_ips[i]))
            self.spsessions[0].execute("interface tunnel %s admin up" % tunnel)
            assert_true(self.verifyTunnelUp(tunnel))

    def createRoutePolicy(self):
        tgs = [[self.tgs[0], self.tgs[1]], [self.tgs[2], self.tgs[3]]]
        for i, tg in enumerate(tgs):
            self.step.genStep("Create route policy and set Destination with the user added tunnel %s." % self.cus_tunnel[i])
            self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.priority[i], tg[0]['datapath_ip'], tg[1]['datapath_ip']))
            self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority[i], self.cus_tunnel[i]))