import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.networking_hair_pinning_with_vrf
]
class TestTc10InternalHairPinningWithRegion1ToRegion2VrfBlueToRedDnatTranslateVlanSubifFwTrustToUntrust(SystemVxoaHairPinningWithVrfTemp, SystemVxoaHairPinningTemp, SystemVxoaVRFTemp, TestCase):
    """
    VXOA-59731 : test_tc10_internal_hair_pinning_with_region1_to_region2_vrf_blue_to_red_dnat_translate_vlan_subif_fw_trust_to_untrust
    1. Create Region1 and Region2 
    2. Assign 1 HUB and 1 Spoke on each regions
    3. Configure Sub-interface on the appliances with IP and VLAN assigned
    4. Configure Firewall Zones trust and untrust
    5. Configure vrf non-default(Blue) segment with Trust zone on one side and non-default(Red) segment with UnTrust zone on the other
    6. Configure DNAT with translation at the server side for inter-segment traffic allow,
    7. Configure Security policy to allow from src zone to dst zone
    8. Configure Sub-interface on TG's
    9. Send Traffic from TGA to WAN accessible IP of TGB
    10. Check the flows to see the hairpin flows on the HUB1 in Region1 and then on HUB2 in Region2 
    11. Check the vrf on the flow from the source segment to Destination segment
    author: bharath.g-m
    """

    def init(self):
        self.appA_params = {
            "appliance": self.sps[0],
            # "lan0":[
            self.appA_lan_ifaces[0]: [
                {
                    "vrf": self.dep_vrfs[1],
                    "zone": self.dep_zones[1],
                    "label": self.all_lan_labels[0],
                    "ip": self.lan0_subiface_ip[0],  # spa lan0 sub ifcae ip
                    "vlan": self.lan0_vlan[0]
                }]
        }
        self.appB_params = {
            "appliance": self.sps[1],
            # "lan0":[
            self.appB_lan_ifaces[0]: [
                {
                    "vrf": self.dep_vrfs[2],
                    "zone": self.dep_zones[2],
                    "label": self.all_lan_labels[0],
                    "ip": self.lan0_subiface_ip[1],  ## spb lan0 sub ifcae ip
                    "vlan": self.lan0_vlan[0]
                }]
        }
        # tunnels count
        self.tunnels_count = [1,1,2]
        # default port testing
        self.ports = [['0'],['2153'],['5001']]
        # expected flow go through tunnel
        self.exp_flows = 2
        # sometime outbound tunnel is 'None' for iperf return
        self.exp_tn = ['to_autovrfhp-ecvd_hairpin_vrf', 'to_autovrfhp-ecva_hairpin_vrf', 'None']
        self.exp_tn_hub2 = ['to_autovrfhp-ecvb_hairpin_vrf', 'to_autovrfhp-ecvc_hairpin_vrf', 'None']


    def test_tc10_internal_hair_pinning_with_region1_to_region2_vrf_blue_to_red_dnat_translate_vlan_subif_fw_trust_to_untrust(self):
        self.assignRegions()
        self.add_zones(self.fw_zones)
        self.add_sub_interface(self.sps[0], self.appA_lan_ifaces[0], self.lan0_subiface_ip[0], vlan=self.lan0_vlan[0],
                               update_dep=self.appA_params[self.appA_lan_ifaces[0]][0].copy(), zone_update=True)  # without copy zones getting updated inside update_deplyoment profile
        self.add_sub_interface(self.sps[1], self.appB_lan_ifaces[0], self.lan0_subiface_ip[1], vlan=self.lan0_vlan[0],
                               update_dep=self.appB_params[self.appB_lan_ifaces[0]][0].copy(), zone_update=True)
        self.get_zone_id_vrf(segment_name="Blue")

        self.addIntersegment_DNAT(src_segment="Blue", dst_segment="Red", dst_ip=self.spb_wan0 + "/32", trans_dst_ip=self.eth1_subiface_ip[1] + "/32")
        self.addIntersegment_DNAT(src_segment="Red", dst_segment="Blue", dst_ip=self.eth1_subiface_ip[0] + "/32")
        self.addSecurityPolicy_vrf(src_zone=self.dep_zones[1], dst_zone=self.dep_zones[2], src_segment="Blue",
                                   dst_segment="Red", action="allow")
        self.addSecurityPolicy_vrf(src_zone=self.dep_zones[2], dst_zone=self.dep_zones[1], src_segment="Red",
                                   dst_segment="Blue", action="allow")

        self.step.genStep("Create tga eth1.10 IP address")
        try:
            self.traffic_sess = self.tgs[0]['tgsess']

            self.traffic_sess.execute("ip link add link %s name %s.%s type vlan id %s" % (
            self.tgs[0]['datapath_if'], self.tgs[0]['datapath_if'], self.lan0_vlan[0], self.lan0_vlan[0]))
            self.traffic_sess.execute("ifconfig %s.%s %s/24 netmask 255.255.255.0 up" % (
            self.tgs[0]['datapath_if'], self.lan0_vlan[0], self.eth1_subiface_ip[0]))
            self.step.genInfo("Waiting for command to get completed")
            time.sleep(30)
            self.traffic_sess.execute(
                "ip route add %s/24 via %s" % (
                self.lan0_sub_int_nw[1], self.lan0_subiface_ip[0]))
            self.traffic_sess.execute(
                "ip route add %s/32 via %s" % (
                    self.spb_wan0, self.lan0_subiface_ip[0]))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))

        self.step.genStep("Create tgb eth1.10 IP address")
        try:
            self.traffic_sess = self.tgs[1]['tgsess']

            self.traffic_sess.execute("ip link add link %s name %s.%s type vlan id %s" % (
                self.tgs[1]['datapath_if'], self.tgs[1]['datapath_if'], self.lan0_vlan[0], self.lan0_vlan[0]))
            self.traffic_sess.execute("ifconfig %s.%s %s/24 netmask 255.255.255.0 up" % (
                self.tgs[1]['datapath_if'], self.lan0_vlan[0], self.eth1_subiface_ip[1]))
            self.step.genInfo("Waiting for command to get completed")
            time.sleep(30)
            self.traffic_sess.execute(
                "ip route add %s/24 via %s" % (
                    self.lan0_sub_int_nw[0], self.lan0_subiface_ip[1]))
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
        # pinging(self.tgs[0], self.spb_wan0)
        logger.info("Executing : ping %s > /dev/null &" % self.spb_wan0)
        self.tgs[0]['tgsess'].execute("ping %s > /dev/null &" % self.spb_wan0)
        time.sleep(300)
        self.__waitAndVerifyFlows(2, 0, self.exp_tn)
        self.__waitAndVerifyFlows(3, 0, self.exp_tn_hub2)
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])
        self.flowReset()
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

        # test tcpperf
        self.step.genStep('Send traffic with tcpperf')
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ports=self.ports[1], server_public_ip=self.spb_wan0)
        self.__waitAndVerifyFlows(2, 1, self.exp_tn)
        self.__waitAndVerifyFlows(3, 1, self.exp_tn_hub2)
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        self.flowReset()
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

        # test iperf
        self.step.genStep('Send traffic with iperf')
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.ports[2], server_public_ip=self.spb_wan0)
        self.__waitAndVerifyFlows(2, 2, self.exp_tn)
        self.__waitAndVerifyFlows(3, 2, self.exp_tn_hub2)
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        self.flowReset()
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

    def __waitAndVerifyFlows(self, sp=0, ps=0, exp_tn=[], wait_time=60):
        self.step.genInfo('Sleep %d seconds for flow status to be changed from nexthop_ to tunnel' % wait_time)
        wait_time = 30 if (0 < self.vxoa_version <= 816) else wait_time
        time.sleep(wait_time)
        self.step.genStep('Check and verify flows on %s' % self.sp_name[sp])
        ret = self.flowscli.verifyFlowsCount(spsession=self.spsessions[sp],
                                             expected=self.exp_flows,
                                             ports=self.ports[ps],
                                             src_ip=self.eth1_subiface_ip[0],
                                             dst_ip=self.eth1_subiface_ip[1]
                                             )
        assert_true(ret)
        assert_true(self.flowscli.flows['Flows'][0]['tunnel'] in exp_tn)
        assert_true(self.flowscli.flows['Flows'][0]['SVRF'] in "Blue", "Source vrf is correct")
        assert_true(self.flowscli.flows['Flows'][0]['DVRF'] in "Red", "Destination vrf is correct")
        assert_true(self.flowscli.flows['Flows'][1]['tunnel'] in exp_tn)
        assert_true(self.flowscli.flows['Flows'][1]['SVRF'] in "Blue", "Source vrf is correct")
        assert_true(self.flowscli.flows['Flows'][1]['DVRF'] in "Red", "Destination vrf is correct")
        ##### Check flow on Hub
        act_details = self.getFlowDetailRest(self.eth1_subiface_ip[0], self.eth1_subiface_ip[1], self.ports[ps][0], self.sps[sp], exp_tn[0])
        act_details_general = act_details['General']

        expected_rx_action = exp_tn[0]
        actual_rx_action = act_details_general['Route']['Rx Action']
        self.step.genInfo("Expected Rx Action:%s, Actual Rx Action: %s" % (expected_rx_action, actual_rx_action))

        expected_lan_routing = "HAIRPIN2"
        actual_lan_routing = act_details_general['Route']['LAN routing']
        self.step.genInfo(
            "Expected LAN Routing:%s, Actual LAN routing: %s" % (expected_lan_routing, actual_lan_routing))

        assert_equal(expected_rx_action, actual_rx_action)
        assert_equal(expected_lan_routing, actual_lan_routing)

        act_details = self.getFlowDetailRest(self.eth1_subiface_ip[0], self.eth1_subiface_ip[1], self.ports[ps][0], self.sps[sp], exp_tn[1])
        act_details_general = act_details['General']

        expected_rx_action = exp_tn[1]
        actual_rx_action = act_details_general['Route']['Rx Action']
        self.step.genInfo("Expected Rx Action:%s, Actual Rx Action: %s" % (expected_rx_action, actual_rx_action))

        expected_lan_routing = "HAIRPIN1"
        actual_lan_routing = act_details_general['Route']['LAN routing']
        self.step.genInfo(
            "Expected LAN Routing:%s, Actual LAN routing: %s" % (expected_lan_routing, actual_lan_routing))

        assert_equal(expected_rx_action, actual_rx_action)
        assert_equal(expected_lan_routing, actual_lan_routing)

    def assignRegions(self):
        self.step.genStep("Assign Regions to appliances.")
        sp_region = []
        region_id = []
        regions_rest = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        for region in self.regions:
            for data in regions_rest:
                if region == data['regionName']:
                    region_id.append(data['regionId'])
        for nepk in [self.spoke_nepk, self.hub_nepk]:
            sp_region.append({"nePk": nepk, "regionId": region_id[0]})
        for nepk in [self.spoke2_nepk, self.hub2_nepk]:
            sp_region.append({"nePk": nepk, "regionId": region_id[1]})
        postGmsRestSession(GmsRestURL.REGIONS_APP, sp_region)
    def tearDown(self):
        try:
            self.step.genStep('Stop flow')
            pingAbort(self.tgs[0])
            pingAbort(self.tgs[1])
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            # delete sub-interfaces in app
            self.del_sub_interface(self.sps[0], self.appA_lan_ifaces[0], self.lan0_subiface_ip[0],
                                   vlan=self.lan0_vlan[0])
            self.del_sub_interface(self.sps[1], self.appB_lan_ifaces[0], self.lan0_subiface_ip[1],
                                   vlan=self.lan0_vlan[0])
            self.deleteIntersegment_DNAT(segment="Blue")
            self.deleteIntersegment_DNAT(segment="Red")
            self.step.genStep("delete tga sub-interface and IP address, add route")
            try:
                self.traffic_sess = self.tgs[0]['tgsess']
                self.traffic_sess.execute("ip link del %s.%s" % (self.tgs[0]['datapath_if'], self.lan0_vlan[0]))
            except Exception as e:
                self.step.genStep("Exception: {}".format(e))
            self.step.genStep("delete tgb sub-interface and IP address, add route")
            try:
                self.traffic_sess = self.tgs[1]['tgsess']

                self.traffic_sess.execute("ip link del %s.%s" % (self.tgs[1]['datapath_if'], self.lan0_vlan[0]))
            except Exception as e:
                self.step.genStep("Exception: {}".format(e))
            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
