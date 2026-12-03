import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.networking_hair_pinning_with_vrf,
    pytest.mark.test_tc11_external_hair_pinning_with_vrf_inline_router
]
class TestTc11ExternalHairPinningWithVrfInlineRouter(SystemVxoaHairPinningWithVrfTemp, SystemVxoaHairPinningTemp, SystemVxoaVRFTemp, TestCase):
    """
    VXOA-59732 : test_tc11_external_hair_pinning_with_vrf_inline_router
    1. Configre Appliances in Region1
    2. Apply overlay of Regional Hub-and-Spoke
    3. Disable the int-hairpin on the Hub so that Hub prepared for the External hair-pin
    4. Configure the routing in the tgc2 to act as router
    5. Add route from WAN to forward to LAN in the HUB 
    6. Send traffic from TGA to TGB
    7. Check the flows on the HUB that it forwards to LAN and then return flow to the destination
    author: bharath.g-m
    """

    def init(self):
        # TGs
        self.tgs_name = ['autovrfhp-tgb1', 'autovrfhp-tga1', 'autovrfhp-tgc2']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')

        # vxc wan0
        self.tgc2_eth2 = self.tb_para['tgc2-eth2']
        # tunnels count
        self.tunnels_count = [1,1,2]
        # default port testing
        self.ports = [['0'],['2153'],['5001']]
        # expected flow go through tunnel
        self.exp_flows = 1
        # sometime outbound tunnel is 'None' for iperf return
        self.exp_tn = ['to_autovrfhp-ecvb_hairpin_vrf', 'to_autovrfhp-ecva_hairpin_vrf', 'None']

    def test_tc11_external_hair_pinning_with_vrf_inline_router(self):
        self.assignRegions()
        self.addStaticRoutesOnSp(sp=self.sps[2], segment="Default", prefixes=["0.0.0.0/0"], nexthop=self.tgc2_eth2, interface="default", metric=10,
                            dir="FROM_WAN")
        self.get_zone_id_vrf(segment_name="Default")
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True,
                                           interfaces=[self.drive_data["apply_vrf_interface"][1],
                                                       self.drive_data["apply_vrf_interface"][0]], labels=None,
                                           fwmodes=None, vrfs=["Default", "Default"],
                                           zones=["Default", "Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True,
                                           interfaces=[self.drive_data["apply_vrf_interface"][1],
                                                       self.drive_data["apply_vrf_interface"][0]], labels=None,
                                           fwmodes=None, vrfs=["Default", "Default"],
                                           zones=["Default", "Default"])

        self.confgiHairPin(self.spsessions[2], 'disable')
        try:
            self.traffic_sess = self.tgs[2]['tgsess']
            self.traffic_sess.execute("ip route add %s/32 via %s" % (
                    self.tgs[0]['datapath_ip'], self.spc_lan2))
            self.traffic_sess.execute("ip route add %s/32 via %s" % (
                    self.tgs[1]['datapath_ip'], self.spc_lan1))
            self.traffic_sess.execute("modprobe iptable_nat")
            self.traffic_sess.execute("echo 1 > /proc/sys/net/ipv4/ip_forward")
            self.traffic_sess.execute("iptables -t nat -A POSTROUTING -o eth1 -j MASQUERADE")
            self.traffic_sess.execute("iptables -t nat -A POSTROUTING -o eth2 -j MASQUERADE")
            self.traffic_sess.execute("iptables -A FORWARD -i eth1 -j ACCEPT")
            self.traffic_sess.execute("iptables -A FORWARD -i eth2 -j ACCEPT")
            self.step.genInfo("Waiting for command to get completed")
            time.sleep(30)
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))

        self.step.genStep("add route in tgb to tga")
        try:
            self.traffic_sess = self.tgs[0]['tgsess']
            self.traffic_sess.execute(
                "ip route add %s/32 via %s" % (
                    self.tgs[1]['datapath_ip'], self.spb_lan0))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        self.step.genStep("add route in tga to tgb")
        try:
            self.traffic_sess = self.tgs[1]['tgsess']
            self.traffic_sess.execute(
                "ip route add %s/32 via %s" % (
                    self.tgs[0]['datapath_ip'], self.spa_lan0))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        # erase network memory
        self.systemNetworkMemoryErase()
        # send and verify flow
        self.__sendAndVerifyFlow()

    def __sendAndVerifyFlow(self):
        self.step.genStep('Stop all sending flows')
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        self.flowReset()
        self.step.genStep('Sleep 30 seconds')
        time.sleep(30)

        # test icmp
        self.step.genStep('Send traffic with ping')
        pinging(self.tgs[0], self.tgs[1])
        self.__waitAndVerifyFlows(2, 0, self.exp_tn)
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])
        self.flowReset()
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

        # test tcpperf
        self.step.genStep('Send traffic with tcpperf')
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ports=self.ports[1])
        self.__waitAndVerifyFlows(2, 1, self.exp_tn)
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        self.flowReset()
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

        # test iperf
        self.step.genStep('Send traffic with iperf')
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.ports[2])
        self.__waitAndVerifyFlows(2, 2, self.exp_tn)
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        self.flowReset()
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

    def __waitAndVerifyFlows(self, sp=0, ps=0, exp_tn=[] , wait_time=60):
        self.step.genInfo('Sleep %d seconds for flow status to be changed from nexthop_ to tunnel' % wait_time)
        wait_time = 30 if (0 < self.vxoa_version <= 816) else wait_time
        time.sleep(wait_time)
        self.step.genStep('Check and verify flows on %s' % self.sp_name[sp])
        ret = self.flowscli.verifyFlowsCount(spsession=self.spsessions[sp],
                                             expected=self.exp_flows,
                                             ports=self.ports[ps],
                                             src_ip=self.tgs[0]['datapath_ip'],
                                             dst_ip=self.tgs[1]['datapath_ip']
                                             )
        assert_true(ret)
        assert_true(self.flowscli.flows['Flows'][0]['tunnel'] in self.exp_tn)
        ##### Check flow on Hub
        act_details = self.getFlowDetailRest(self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'], self.ports[ps][0],
                                             self.sps[sp], exp_tn[0])
        act_details_general = act_details['General']

        expected_rx_action = exp_tn[0]
        actual_rx_action = act_details_general['Route']['Rx Action']
        self.step.genInfo("Expected Rx Action:%s, Actual Rx Action: %s" % (expected_rx_action, actual_rx_action))

        expected_wan_routing = exp_tn[0]
        actual_wan_routing = act_details_general['Route']['WAN routing']
        self.step.genInfo(
            "Expected WAN Routing:%s, Actual WAN routing: %s" % (expected_wan_routing, actual_wan_routing))

        assert_equal(expected_rx_action, actual_rx_action)
        assert_equal(expected_wan_routing, actual_wan_routing)


        ret = self.flowscli.verifyFlowsCount(spsession=self.spsessions[sp],
                                             expected=self.exp_flows,
                                             ports=self.ports[ps],
                                             src_ip=self.tgs[2]['datapath_ip'],
                                             dst_ip=self.tgs[1]['datapath_ip']
                                             )
        assert_true(ret)
        assert_true(self.flowscli.flows['Flows'][0]['tunnel'] in self.exp_tn)

        ##### Check flow on Hub
        act_details = self.getFlowDetailRest(self.tgs[2]['datapath_ip'], self.tgs[1]['datapath_ip'], self.ports[ps][0],
                                             self.sps[sp], exp_tn[1])
        act_details_general = act_details['General']

        expected_rx_action = exp_tn[1]
        actual_rx_action = act_details_general['Route']['Rx Action']
        self.step.genInfo("Expected Rx Action:%s, Actual Rx Action: %s" % (expected_rx_action, actual_rx_action))

        expected_wan_routing = exp_tn[1]
        actual_wan_routing = act_details_general['Route']['WAN routing']
        self.step.genInfo(
            "Expected WAN Routing:%s, Actual WAN routing: %s" % (expected_wan_routing, actual_wan_routing))

        assert_equal(expected_rx_action, actual_rx_action)
        assert_equal(expected_wan_routing, actual_wan_routing)

    def tearDown(self):
        try:
            self.step.genStep('Stop flow')
            pingAbort(self.tgs[0])
            pingAbort(self.tgs[1])
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            self.confgiHairPin(self.spsessions[2], 'enable')
            self.removeStaticRoutesOnSp(sp=self.sps[2], segment="Default", prefixes=["0.0.0.0/0"])
            try:
                self.traffic_sess = self.tgs[2]['tgsess']
                self.traffic_sess.execute("ip route del %s/32 via %s" % (
                    self.tgs[0]['datapath_ip'], self.spc_lan2))
                self.traffic_sess.execute("ip route del %s/32 via %s" % (
                    self.tgs[1]['datapath_ip'], self.spc_lan1))
                self.traffic_sess.execute("iptables -t nat -D POSTROUTING -o eth1 -j MASQUERADE")
                self.traffic_sess.execute("iptables -t nat -D POSTROUTING -o eth2 -j MASQUERADE")
                self.traffic_sess.execute("iptables -D FORWARD -i eth1 -j ACCEPT")
                self.traffic_sess.execute("iptables -D FORWARD -i eth2 -j ACCEPT")
                self.step.genInfo("Waiting for command to get completed")
                time.sleep(30)
            except Exception as e:
                self.step.genStep("Exception: {}".format(e))
            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)