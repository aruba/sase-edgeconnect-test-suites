import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.networking_hair_pinning_with_vrf,
    pytest.mark.test_tc05_internal_hair_pinning_with_vrf_default_to_nondefault_vrf_dnat_translate
]
class TestTc05InternalHairPinningWithVrfDefaultToNondefaultVrfDnatTranslate(SystemVxoaHairPinningWithVrfTemp, SystemVxoaHairPinningTemp, SystemVxoaVRFTemp, TestCase):
    """
    VXOA-59726 : test_tc05_internal_hair_pinning_with_vrf_default_to_nondefault_vrf_dnat_translate
    1. Configure vrf default segment on one side and non-default(Blue) segment on the other
    2. Configure DNAT for inter-segment traffic allow with NAT Translation at the server side 
    3. Send Traffic from TGA to WAN IP of the TGB
    4. Check the flows to see the hairpin flows on the HUB
    5. Check the vrf on the flow from the source segment to Destination segment
    author: bharath.g-m
    """

    def init(self):
        # tunnels count
        self.tunnels_count = [1,1,2]
        # default port testing
        self.ports = [['0'],['2153'],['5001']]
        # expected flow go through tunnel
        self.exp_flows = 2
        # sometime outbound tunnel is 'None' for iperf return
        self.exp_tn = ['to_autovrfhp-ecvb_hairpin_vrf', 'to_autovrfhp-ecva_hairpin_vrf', 'None']


    def test_tc05_internal_hair_pinning_with_vrf_default_to_nondefault_vrf_dnat_translate(self):
        self.get_zone_id_vrf(segment_name="Blue")
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True,
                                           interfaces=[self.drive_data["apply_vrf_interface"][1],
                                                       self.drive_data["apply_vrf_interface"][0]], labels=None, fwmodes=None, vrfs=["Default", "Default"],
                                           zones=["Default", "Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True,
                                           interfaces=[self.drive_data["apply_vrf_interface"][1],
                                                       self.drive_data["apply_vrf_interface"][0]], labels=None, fwmodes=None, vrfs=["Blue", "Blue"],
                                           zones=["Default", "Default"])
        self.addIntersegment_DNAT(src_segment="Default", dst_segment="Blue", dst_ip=self.spb_wan0 + "/32", trans_dst_ip=self.tgs[1]['datapath_ip'] + "/32")
        self.addIntersegment_DNAT(src_segment="Blue", dst_segment="Default", dst_ip=self.tgs[0]['datapath_ip'] + "/32")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="Default",
                                   dst_segment="Blue", action="allow")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="Blue",
                                   dst_segment="Default", action="allow")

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
        # pinging(self.tgs[0], self.spb_wan0)
        logger.info("Executing : ping %s > /dev/null &" % self.spb_wan0)
        self.tgs[0]['tgsess'].execute("ping %s > /dev/null &" % self.spb_wan0)
        self.__waitAndVerifyFlows(2, 0)
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])
        self.flowReset()
        self.step.genStep('Sleep 30 seconds')
        time.sleep(30)

        # test tcpperf
        self.step.genStep('Send traffic with tcpperf')
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ports=self.ports[1], server_public_ip=self.spb_wan0)
        self.__waitAndVerifyFlows(2, 1)
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        self.flowReset()
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

        # test iperf
        self.step.genStep('Send traffic with iperf')
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.ports[2], server_public_ip=self.spb_wan0)
        self.__waitAndVerifyFlows(2, 2)
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        self.flowReset()
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

    def __waitAndVerifyFlows(self, sp=0, ps=0, wait_time=60):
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
        assert_true(self.flowscli.flows['Flows'][0]['SVRF'] in "Default", "Source vrf is correct")
        assert_true(self.flowscli.flows['Flows'][0]['DVRF'] in "Blue", "Destination vrf is correct")
        assert_true(self.flowscli.flows['Flows'][1]['tunnel'] in self.exp_tn)
        assert_true(self.flowscli.flows['Flows'][1]['SVRF'] in "Default", "Source vrf is correct")
        assert_true(self.flowscli.flows['Flows'][1]['DVRF'] in "Blue", "Destination vrf is correct")
        act_details = self.getFlowDetailRest(self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'], self.ports[ps][0],
                                             self.sps[sp], self.exp_tn[0])
        act_details_general = act_details['General']

        expected_rx_action = self.exp_tn[0]
        actual_rx_action = act_details_general['Route']['Rx Action']
        self.step.genInfo("Expected Rx Action:%s, Actual Rx Action: %s" % (expected_rx_action, actual_rx_action))

        expected_lan_routing = "HAIRPIN2"
        actual_lan_routing = act_details_general['Route']['LAN routing']
        self.step.genInfo(
            "Expected LAN Routing:%s, Actual LAN routing: %s" % (expected_lan_routing, actual_lan_routing))

        assert_equal(expected_rx_action, actual_rx_action)
        assert_equal(expected_lan_routing, actual_lan_routing)

        act_details = self.getFlowDetailRest(self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'], self.ports[ps][0],
                                             self.sps[sp], self.exp_tn[1])
        act_details_general = act_details['General']

        expected_rx_action = self.exp_tn[1]
        actual_rx_action = act_details_general['Route']['Rx Action']
        self.step.genInfo("Expected Rx Action:%s, Actual Rx Action: %s" % (expected_rx_action, actual_rx_action))

        expected_lan_routing = "HAIRPIN1"
        actual_lan_routing = act_details_general['Route']['LAN routing']
        self.step.genInfo(
            "Expected LAN Routing:%s, Actual LAN routing: %s" % (expected_lan_routing, actual_lan_routing))

        assert_equal(expected_rx_action, actual_rx_action)
        assert_equal(expected_lan_routing, actual_lan_routing)

    def tearDown(self):
        try:
            self.step.genStep('Stop flow')
            pingAbort(self.tgs[0])
            pingAbort(self.tgs[1])
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            self.deleteIntersegment_DNAT(segment="Default")
            self.deleteIntersegment_DNAT(segment="Blue")
            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)