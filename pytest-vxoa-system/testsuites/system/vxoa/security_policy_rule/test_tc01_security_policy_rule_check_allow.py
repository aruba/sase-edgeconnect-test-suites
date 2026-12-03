import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.security_policy_rule_check,
    pytest.mark.test_tc01_security_policy_rule_check_allow
]
class TestTc01SecurityPolicyRuleCheckAllow(SystemVxoaSecurityPolicyRuleCheckTemp,SystemVxoaVRFTemp, TestCase):
    """
    VXOA-60429 : test_tc01_security_policy_rule_check_allow
    CFD VXOA-54702 and GMS-17882 , TE-803
    1. Configure the Appliacnces for the VLAN configs with the new label
    2. Configure tg for the sub-interface and routes
    3. Configure Security policy rule to allow traffic
    4. Check for the flow details
    5. Configure the security policy to deny
    6. Check for the flow details with the denied entries and reason
    Features covered: Security policy rule, ACL, VLAN
    author: bharath.g-m
    """

    def init(self):
        self.appA_params = {
            "appliance":self.sps[0],
           # "lan0":[
            self.appA_lan_ifaces[0]:[
                {
                "vrf":self.default_list[0],
                "zone": self.default_list[0],
                "label": self.new_lan_labels[0],
                "ip": self.lan0_subiface_ip[0],   # spa lan0 sub ifcae ip
                "vlan": self.lan0_vlan[0]
            }]
        }
        self.appB_params = {
            "appliance": self.sps[1],
            # "lan0":[
            self.appB_lan_ifaces[0]: [
                {
                    "vrf": self.default_list[0],
                    "zone": self.default_list[0],
                    "label": self.new_lan_labels[0],
                    "ip": self.lan0_subiface_ip[1],  ## spb lan0 sub ifcae ip
                    "vlan": self.lan0_vlan[0]
                }]
        }

        # tunnels count
        self.tunnels_count = [1,1,2]
        # default port testing
        self.ports = [['0'],['2153'],['5001']]
        # expected flow go through tunnel
        self.exp_flows = [0,1]
        # priority_in_map
        self.priority_in_map = [20000, 'default']
        # sometime outbound tunnel is 'None' for iperf return
        self.exp_tn = ['to_autovrfhp-ecvc_hairpin_vrf', 'None']

    def test_tc01_security_policy_rule_check_allow(self):
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)

        self.add_sub_interface(self.sps[0], self.appA_lan_ifaces[0], self.lan0_subiface_ip[0], vlan=self.lan0_vlan[0],
                               update_dep=self.appA_params[self.appA_lan_ifaces[0]][
                                   0].copy())  # without copy zones getting updated inside update_deplyoment profile
        self.add_sub_interface(self.sps[1], self.appB_lan_ifaces[0], self.lan0_subiface_ip[1], vlan=self.lan0_vlan[0],
                               update_dep=self.appB_params[self.appB_lan_ifaces[0]][0].copy())
        self.step.genStep("Create tga sub-interface and IP address, add route")
        try:
            self.traffic_sess = self.tgs[0]['tgsess']
            self.traffic_sess.execute("ip link add link %s name %s.%s type vlan id %s" % (self.tgs[0]['datapath_if'],self.tgs[0]['datapath_if'],self.lan0_vlan[0],self.lan0_vlan[0]))
            self.traffic_sess.execute("ifconfig %s.%s %s/24 netmask 255.255.255.0 up" % (self.tgs[0]['datapath_if'],self.lan0_vlan[0],self.eth1_subiface_ip[0]))
            self.step.genInfo("Waiting for command to get completed")
            time.sleep(30)
            self.traffic_sess.execute(
                "ip route add %s/24 via %s" % (
                    self.lan0_sub_int_nw[1], self.lan0_subiface_ip[0]))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        self.step.genStep("Create tgb sub-interface and IP address, add route")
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
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="Default",
                                   dst_segment="Default", action="allow",acl="Overlay_" + self.overlay_name, default_action="allow")
        time.sleep(120)
        # erase network memory
        self.systemNetworkMemoryErase()
        # send and verify flow
        self.__sendAndVerifyFlow(exp_tn=self.exp_tn[0], wan_routing=self.exp_tn[0], sec_action='Allow',
                                 priority_in_map=self.priority_in_map[0], expected=self.exp_flows[1], overlay=self.overlay_name)
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="Default",
                                   dst_segment="Default", action="deny",acl="Overlay_" + self.overlay_name, default_action="allow")
        self.__sendAndVerifyFlow(exp_tn=self.exp_tn[1], wan_routing=self.exp_tn[0], sec_action='Deny',
                                 priority_in_map=self.priority_in_map[0], expected=self.exp_flows[1], overlay=self.overlay_name)


    def __sendAndVerifyFlow(self, exp_tn='', wan_routing='', sec_action='', priority_in_map=0, overlay='', expected=0):
        self.step.genStep('Stop all sending flows')
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])
        self.flowReset()
        self.step.genStep('Sleep 30 seconds')
        time.sleep(30)

        # test icmp
        self.step.genStep('Send traffic with ping')
        logger.info("Executing : ping %s > /dev/null &" % self.eth1_subiface_ip[1])
        self.tgs[0]['tgsess'].execute("ping %s > /dev/null &" % self.eth1_subiface_ip[1])
        self.__waitAndVerifyFlows(0, 0, exp_tn, wan_routing, sec_action, priority_in_map, expected, overlay)
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])
        self.flowReset()
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

    def __waitAndVerifyFlows(self, sp=0, ps=0, exp_tn='', wan_routing='', sec_action='', priority_in_map=0, expected=0, overlay='', wait_time=60):
        self.step.genInfo('Sleep %d seconds for flow status to be changed from nexthop_ to tunnel' % wait_time)
        wait_time = 30 if (0 < self.vxoa_version <= 816) else wait_time
        time.sleep(wait_time)
        self.step.genStep('Check and verify flows on %s' % self.sp_name[sp])
        ret = self.flowscli.verifyFlowsCount(spsession=self.spsessions[sp],
                                             expected=expected,
                                             ports=self.ports[ps],
                                             src_ip=self.eth1_subiface_ip[0],
                                             dst_ip=self.eth1_subiface_ip[1]
                                             )
        assert_true(ret)
        self.step.genInfo("Flow:%s" % (self.flowscli.flows['Flows'][0]))
        assert_true(self.flowscli.flows['Flows'][0]['SVRF'] in "Default", "Source vrf is correct")
        assert_true(self.flowscli.flows['Flows'][0]['DVRF'] in "Default", "Destination vrf is correct")
        ##### Check flows
        assert_true(self.verifyFlowsCount(expected, src_ip=self.eth1_subiface_ip[0], dst_ip=self.eth1_subiface_ip[1], ports=self.ports[ps][0], sp=self.sps[sp]))
        act_details = self.getFlowDetailRest(src_ip=self.eth1_subiface_ip[0], dst_ip=self.eth1_subiface_ip[1], port=self.ports[ps][0], sp=self.sps[sp])
        act_details_general = act_details['General']
        expected_rx_action = exp_tn
        actual_rx_action = act_details_general['Route']['Rx Action']
        self.step.genInfo("Expected Rx Action:%s, Actual Rx Action: %s" % (expected_rx_action, actual_rx_action))
        assert_equal(expected_rx_action, actual_rx_action)
        expected_wan_routing = wan_routing
        actual_wan_routing = act_details_general['Route']['WAN routing']
        self.step.genInfo("Expected WAN routing:%s, Actual WAN routing:%s" % (expected_wan_routing, actual_wan_routing))
        assert_equal(expected_wan_routing,actual_wan_routing)
        expected_sec_action = sec_action
        actual_sec_action = act_details_general['Security']['Action']
        self.step.genInfo("Expected Security Action:%s, Actual Action:%s" % (expected_sec_action, actual_sec_action))
        assert_equal(expected_sec_action,actual_sec_action)
        expected_priority_in_map = priority_in_map
        sec_key = 'Priority in Map' if "Priority in Map" in act_details_general['Security'] else 'Priority in Map (ACL)'
        act_details_general['Security'][sec_key] = re.sub(r"\s.*\)", "", act_details_general['Security'][sec_key])
        actual_priority_in_map = act_details_general['Security'][sec_key]
        self.step.genInfo("Expected priority_in_map:%s, Actual priority_in_map:%s" % (expected_priority_in_map, actual_priority_in_map))
        assert_true(str(expected_priority_in_map) in actual_priority_in_map, "Check for the priority_in_map")
        expected_overlay=overlay
        actual_overlay = act_details_general['Route']['Overlay']
        self.step.genInfo("Expected Overlay:%s Actual Overlay:%s" % (expected_overlay,actual_overlay))
        assert_equal(expected_overlay,actual_overlay)

    def tearDown(self):
        try:
            self.step.genStep('Stop flow')
            pingAbort(self.tgs[0])
            pingAbort(self.tgs[1])
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="Default",
                                       dst_segment="Default", action="allow", acl="Overlay_" + self.overlay_name,
                                       default_action="allow", rule='disable', default_rule='disable')
            time.sleep(120)
            # delete sub-interfaces in app
            self.del_sub_interface(self.sps[0], self.appA_lan_ifaces[0], self.lan0_subiface_ip[0],
                                   vlan=self.lan0_vlan[0])
            self.del_sub_interface(self.sps[1], self.appB_lan_ifaces[0], self.lan0_subiface_ip[1],
                                   vlan=self.lan0_vlan[0])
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