import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.networking_hair_pinning_with_vrf,
    pytest.mark.test_tc12_local_internet_breakout_session_affinity_check
]
class TestTc12LocalInternetBreakoutSessionAffinityCheck(SystemVxoaHairPinningWithVrfTemp, SystemVxoaHairPinningTemp, SystemVxoaVRFTemp, TestCase):
    """
    VXOA-60305 : test_tc12_local_internet_breakout_session_affinity_check
    CFD VXOA-56675 , TE-792
    1. Overlay having configured with the Local internet breakout with Hub and Spoke Topology
    2. Add the Route to internet at Hub site
    3. Add route to internet on the TG via Appliance
    4. Send the Ping traffic to check the flow to see Local internet breakout at Spoke
    5. Shut the Spoke interent link
    6. Check for the traffic to take overlay to Hub and has Internet access
    7. Check for Hub has the Hairpin flow
    8. Un shut the internet link on the Spoke appliance
    9. Check for the flow to take the local internet breakout from the spoke itself and traffic should not stick to Overlay due to session affinity
    Features Covered: Local internet breakout, DIA, Hub and spoke, Hairpin flow, VRF
    author: bharath.g-m
    """

    def init(self):
        # tunnels count
        self.tunnels_count = [1,1,2]
        # default port testing
        self.ports = [['0'],['2153'],['5001']]
        # expected flow go through tunnel
        self.exp_flows = 1
        # sometime outbound tunnel is 'None' for iperf return
        self.exp_tn_spoke = ['Passthrough_INET1_hairpin_vrf', 'to_autovrfhp-ecvc_hairpin_vrf']
        self.exp_tn = ['to_autovrfhp-ecva_hairpin_vrf', 'Passthrough_INET1_hairpin_vrf', 'None']

    def test_tc12_local_internet_breakout_session_affinity_check(self):
        self.assignRegions()

        self.step.genStep("add route in Hub to Internet")
        self.addStaticRoutesOnSp(sp=self.sps[2], segment="Default", prefixes=["0.0.0.0/0"], nexthop=self.internet_gatewayip[0])

        self.step.genStep("add route in tga to Internet")
        try:
            self.traffic_sess = self.tgs[0]['tgsess']
            self.traffic_sess.execute(
                "ip route add %s/32 via %s" % (
                    self.internet_dnsip[0], self.spa_lan0))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        #erase network memory
        self.systemNetworkMemoryErase()

        self.step.genStep("Check for the Internet Breakout locally")
        # send and verify flow
        self.step.genStep('Stop all sending flows')
        pingAbort(self.tgs[0])
        self.flowReset()
        self.step.genStep('Sleep 30 seconds')
        time.sleep(30)
        # test icmp
        self.step.genStep('Send traffic with ping to Internet DNS')
        self.sendTraffic()
        self.waitAndVerifyFlows_spoke(0, 0, self.exp_tn_spoke[0])

        self.step.genStep("Shut the Internet WAN interface on the Appliance")
        self.spsessions[0].execute("interface %s shutdown" % self.dep_interfaces[1])

        self.step.genStep("Check for the Internet takes Overlay")
        self.step.genStep('Sleep 70 seconds')
        time.sleep(70)
        self.__waitAndVerifyFlows(2, 0)
        self.waitAndVerifyFlows_spoke(0, 0, self.exp_tn_spoke[1])
        self.step.genStep('Sleep 30 seconds')
        time.sleep(30)


        self.step.genStep("Unshut the Internet WAN interface on the Appliance")
        self.spsessions[0].execute("no interface %s shutdown" % self.dep_interfaces[1])
        self.step.genStep('1st within 60 seconds check the traffic to see it takes the overlay')
        self.__waitAndVerifyFlows(2, 0)
        self.waitAndVerifyFlows_spoke(0, 0, self.exp_tn_spoke[1])
        pingAbort(self.tgs[0])
        self.sendTraffic()
        self.__waitAndVerifyFlows(2, 0)
        self.waitAndVerifyFlows_spoke(0, 0, self.exp_tn_spoke[1])
        pingAbort(self.tgs[0])

        self.step.genStep('2nd Sleep 70 seconds')
        time.sleep(70)
        self.step.genStep(
            'Send traffic with ping to check local breakout now as traffic should not stick to Overlay due to session affinity')
        self.sendTraffic()
        self.waitAndVerifyFlows_spoke(0, 0, self.exp_tn_spoke[0])
        pingAbort(self.tgs[0])
        self.flowReset()

    def waitAndVerifyFlows_spoke(self, sp=0, ps=0, exp_tn=[]):
        ##### Check flow on Hub
        act_details = self.getFlowDetailRest(self.tgs[0]['datapath_ip'], self.internet_dnsip[0], self.ports[ps][0],
                                             self.sps[sp], exp_tn)
        act_details_general = act_details['General']

        expected_rx_action = exp_tn
        actual_rx_action = act_details_general['Route']['Rx Action']
        self.step.genInfo("Expected Rx Action:%s, Actual Rx Action: %s" % (expected_rx_action, actual_rx_action))

        expected_wan_routing = exp_tn
        actual_wan_routing = act_details_general['Route']['WAN routing']
        self.step.genInfo(
            "Expected WAN Routing:%s, Actual WAN routing: %s" % (expected_wan_routing, actual_wan_routing))

        assert_equal(expected_rx_action, actual_rx_action)
        assert_true(expected_wan_routing in actual_wan_routing, "Check expected wan_routing")

    def getFlowDetailRest(self, src_ip, dst_ip, port, sp, outbound_tunnel):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo(flows)
        flow = [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]]) and outbound_tunnel == str(x[28])][0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def __waitAndVerifyFlows(self, sp=0, ps=0):
        self.step.genStep('Check and verify flows on %s' % self.sp_name[sp])
        ##### Check flow on Hub
        act_details = self.getFlowDetailRest(self.tgs[0]['datapath_ip'], self.internet_dnsip[0], self.ports[ps][0], self.sps[sp], self.exp_tn[0])
        act_details_general = act_details['General']

        expected_rx_action = self.exp_tn[0]
        actual_rx_action = act_details_general['Route']['Rx Action']
        self.step.genInfo("Expected Rx Action:%s, Actual Rx Action: %s" % (expected_rx_action, actual_rx_action))

        expected_lan_routing = "HAIRPIN1"
        actual_lan_routing = act_details_general['Route']['LAN routing']
        self.step.genInfo(
            "Expected LAN Routing:%s, Actual LAN routing: %s" % (expected_lan_routing, actual_lan_routing))

        assert_equal(expected_rx_action, actual_rx_action)
        assert_equal(expected_lan_routing, actual_lan_routing)

        act_details = self.getFlowDetailRest(self.tgs[0]['datapath_ip'], self.internet_dnsip[0], self.ports[ps][0], self.sps[sp], self.exp_tn[1])
        act_details_general = act_details['General']

        expected_rx_action = self.exp_tn[1]
        actual_rx_action = act_details_general['Route']['Rx Action']
        self.step.genInfo("Expected Rx Action:%s, Actual Rx Action: %s" % (expected_rx_action, actual_rx_action))

        expected_lan_routing = "HAIRPIN2"
        actual_lan_routing = act_details_general['Route']['LAN routing']
        self.step.genInfo(
            "Expected LAN Routing:%s, Actual LAN routing: %s" % (expected_lan_routing, actual_lan_routing))

        assert_equal(expected_rx_action, actual_rx_action)
        assert_equal(expected_lan_routing, actual_lan_routing)

    def sendTraffic(self):
        logger.info("Executing : ping %s > /dev/null &" % self.internet_dnsip[0])
        self.tgs[0]['tgsess'].execute("ping %s > /dev/null &" % self.internet_dnsip[0])
        time.sleep(30)

    def tearDown(self):
        try:
            self.step.genStep('Stop flow')
            pingAbort(self.tgs[0])
            self.removeStaticRoutesOnSp(sp=self.sps[2], segment="Default", prefixes=["0.0.0.0/0"])
            self.spsessions[0].execute("no interface %s shutdown" % self.dep_interfaces[1])
            self.step.genStep("delete tga sub-interface and IP address, add route")
            try:
                self.traffic_sess = self.tgs[0]['tgsess']
                self.traffic_sess.execute("ip route del %s" % self.internet_dnsip[0])
            except Exception as e:
                self.step.genStep("Exception: {}".format(e))
            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)