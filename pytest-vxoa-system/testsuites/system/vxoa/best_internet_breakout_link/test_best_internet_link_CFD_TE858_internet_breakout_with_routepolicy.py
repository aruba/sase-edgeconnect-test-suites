import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v2,
    pytest.mark.CFD_TE_858,
    pytest.mark.test_best_internet_link_CFD_TE858_internet_breakout_with_routepolicy
]
class TestBestInternetLinkCFDTE858Routepolicy(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    Jira id: VXOA-61442
    TE-858: Route policy interaction with hairpinning involving passthrough and tunnels
    1. Configure BIO in hub and spoke model
    2. Add route policy with src IP wanenm IP and dst ip: tg ip. on appA and appB
    3. Send trf from wanem to tg
    4.Verify flows and then after 60 sec again verify flows(reclassification will happen)
    5. Add route policy on APPA for return traffic
    6 verify traffic
    author:Daneswari
    """
    def init(self):
        self.max_tun = 2
        self.ol_data = {
                "name": self.overlay_name,
                "topology": {
                    "topologyType": 1,
                    "hubs": [self.a_ne],
                    "useRegions": False,
                    "externalHubs": []
                },
                "match": {
                    "overlayAcl": "{\"data\":{\"Overlay_%s\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % self.overlay_name
                },
                "brownoutThresholds": {
                    "loss": 0,
                    "latency": 0,
                    "jitter": 0
                },
                "wanPorts": {
                    "primary": [str(self.wan_labels[self.drive_data['wan_labels'][0]]),
                                str(self.wan_labels[self.drive_data['wan_labels'][1]])],  # MPLS
                    "secondary": [],
                    "backup": [],
                    "multiCrossConnect": {}
                },
                "bondingPolicy": 3,
                "useBackupOnBrownout": False,
                "pathLoading": 1,
                "minFecPercentage": 0,
                "maxFecPercentage": 20,
                "disqualifyBehavior": 2,
                "linkReorderFrequency": 2,
                "minPOCWait": 0,
                "maxPOCWait": 100,
                "fecWaitTime": 80,
                "useSecondaryOnBrownout": False,
                "trafficClass": "1",
                "boostTraffic": False,
                "overlayFallbackOption": "1",
                "lanDscp": "trust-lan",
                "wanDscp": "be",
                "internetPolicy": {
                    "policyList": [
                        "backhaul_via_overlay"
                    ],
                    "localBreakout": {
                        "primary": [],
                        "backup": []
                    },
                    "pathLoad": 2,
                    "serviceLevelObjective": 2,
                    "brownoutLossThreshold": 0,
                    "brownoutLatencyThreshold": 0,
                    "brownoutJitterThreshold": 0,
                    "bandwidthThreshold": 80,
                    "excludeBrownoutLinks": self.excludeBrownoutLinks
                },
                "hubInternetPolicies": {
                    self.a_ne: {
                        "policyList": [
                            "local_breakout",
                            "backhaul_via_overlay"
                        ],
                        "localBreakout": {
                            "primary": [str(self.wan_labels[self.drive_data['wan_labels'][1]])], # INET1
                            "backup": []
                        },
                        "pathLoad": 2,
                        "serviceLevelObjective": 2,
                        "brownoutLossThreshold": 0,
                        "brownoutLatencyThreshold": 0,
                        "brownoutJitterThreshold": 0,
                        "bandwidthThreshold": 80,
                        "excludeBrownoutLinks": self.excludeBrownoutLinks
                    }
                },
                "zoneId": 0
            }
        self.beyond9530 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0442')))
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))

    def get_tunnel_names_appA(self):
        self.step.genStep("Get the tunnel information for ECVA")
        underlay_tunnels = applianceGetBySp(RestURL.TUNNELS, self.sps[0])
        passthrough_tunnels_data = applianceGetBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG, self.sps[0])
        for tunnel_id, tunnel in list(underlay_tunnels.items()):
            if self.drive_data['wan_labels'][1] in tunnel['alias']:
                self.req_appA_underlay_tunnel, self.req_appA_underlay_tunnel_name =  tunnel_id, tunnel['alias']
                break
        for tunnel_id, tunnel in list(passthrough_tunnels_data.items()):
            if self.drive_data['wan_labels'][0]+"_wan0" in tunnel['alias']:
                self.req_appA_passthrough_tunnel, self.req_appA_passthrough_tunnel_name  =  tunnel_id, tunnel['alias']
                break
    def get_tunnel_names_appB(self):
        self.step.genStep("Get the tunnel information for ECVB")
        underlay_tunnels = applianceGetBySp(RestURL.TUNNELS, self.sps[1])
        for tunnel_id, tunnel in list(underlay_tunnels.items()):
            if self.drive_data['wan_labels'][1] in tunnel['alias']:
                self.req_appB_underlay_tunnel, self.req_appB_underlay_tunnel_name =  tunnel_id, tunnel['alias']
                break

    def get_route_policies(self):
        self.get_tunnel_names_appA()
        self.get_tunnel_names_appB()
        self.step.genStep("Get the route policies on ECVA and ECVB")
        self.org_appA_route_policies = applianceGetBySp(RestURL.ROUTE_MAPS, self.sps[0])
        self.org_appB_route_policies = applianceGetBySp(RestURL.ROUTE_MAPS, self.sps[1])
        #self.appA_post_data = self.org_appA_route_policies.copy()
        self.appA_post_data = copy.deepcopy(self.org_appA_route_policies)
        #self.appB_post_data = self.org_appB_route_policies.copy()
        self.appB_post_data = copy.deepcopy(self.org_appB_route_policies)

    def add_route_policy(self):
        #self.tb_para['wanem-eth1'] (165.1), self.tb_para['tgb-eth1'] (168.20), self.tb_para['ecva-wan0-ip'] (165.10)
        #{u'comment': u'', u'self': 110, u'set': {u'0': {u'tun_pri': u'tunnel_1090', u'drop_ena': False, u'self': 0, u'auto_mod': u'default', u'auto_ena': False, u'passthru_shape_ena': True, u'down_action': u'drop', u'auto_overlay': 0, u'passthru_ena': False, u'peer': u'', u'auto_prefif': u'none'}}, u'gms_marked': False,
        # u'match': {u'0': {u'src_ip': u'<redacted-ip>/24', u'dst_ip': u'<redacted-ip>/24', u'self': 0, u'application': u'Icmp', u'acl': u''}}}
        self.appA_post_data['data']['map1']['prio']['110'] = {'comment': '', 'self': 110, 'set': {'0': {'tun_pri':self.req_appA_underlay_tunnel , 'drop_ena': False, 'self': 0, 'auto_mod': 'default', 'auto_ena': False, 'passthru_shape_ena': True, 'down_action': 'drop', 'auto_overlay': 0, 'passthru_ena': False, 'peer': '', 'auto_prefif': 'none'}}, 'gms_marked': False,
                                                            'match': {'0': {'src_ip': self.tb_para['wanem-eth1']+'/24', 'dst_ip': self.tb_para['tgb-eth1']+"/24", 'self': 0, 'application': 'Icmp', 'acl': ''}}}
        #{u'comment': u'', u'self': 110, u'set': {u'0': {u'tun_pri': u'tunnel_1100', u'drop_ena': False, u'self': 0, u'auto_mod': u'default', u'auto_ena': False, u'passthru_shape_ena': True, u'down_action': u'drop', u'auto_overlay': 0, u'passthru_ena': False, u'peer': u'', u'auto_prefif': u'none'}}, u'gms_marked': False,
        # u'match': {u'0': {u'src_ip': u'<redacted-ip>/24', u'dst_ip': u'<redacted-ip>/24', u'self': 0, u'application': u'Icmp', u'acl': u''}}}
        self.appB_post_data['data']['map1']['prio']['110'] = {'comment': '', 'self': 110, 'set': {'0': {'tun_pri': self.req_appB_underlay_tunnel, 'drop_ena': False, 'self': 0, 'auto_mod': 'default', 'auto_ena': False, 'passthru_shape_ena': True, 'down_action': 'drop', 'auto_overlay': 0, 'passthru_ena': False, 'peer': '', 'auto_prefif': 'none'}}, 'gms_marked': False,
                                                              'match': {'0': {'src_ip': self.tb_para['tgb-eth1']+'/24', 'dst_ip': self.tb_para['wanem-eth1']+'/24', 'self': 0, 'application': 'Icmp', 'acl': ''}}}
        appliancePostBySp(RestURL.ROUTE_MAPS, self.appA_post_data, self.sps[0])
        appliancePostBySp(RestURL.ROUTE_MAPS, self.appB_post_data, self.sps[1])

    def add_route_policy_appA(self):
        #{u'comment': u'', u'self': 120, u'set': {u'0': {u'tun_pri': u'passThrough_1087', u'drop_ena': False, u'self': 0, u'auto_mod': u'default', u'auto_ena': False, u'passthru_shape_ena': True, u'down_action': u'drop', u'auto_overlay': 0, u'passthru_ena': False, u'peer': u'', u'auto_prefif': u'none'}}, u'gms_marked': False,
        # u'match': {u'0': {u'src_ip': u'<redacted-ip>/24', u'dst_ip': u'<redacted-ip>/24', u'self': 0, u'application': u'Icmp', u'acl': u''}}}
        self.appA_post_data['data']['map1']['prio']['120'] = {'comment': '', 'self': 120, 'set': {'0': {'tun_pri': self.req_appA_passthrough_tunnel, 'drop_ena': False, 'self': 0, 'auto_mod': 'default', 'auto_ena': False, 'passthru_shape_ena': True, 'down_action': 'drop', 'auto_overlay': 0, 'passthru_ena': False, 'peer': '', 'auto_prefif': 'none'}}, 'gms_marked': False,
                                                              'match': {'0': {'src_ip': self.tb_para['tgb-eth1']+'/24', 'dst_ip': self.tb_para['wanem-eth1']+'/24', 'self': 0, 'application': 'Icmp', 'acl': ''}}}
        appliancePostBySp(RestURL.ROUTE_MAPS, self.appA_post_data, self.sps[0])

    def test_best_internet_link_CFD_TE858_internet_breakout_with_routepolicy(self):
        self.configOverlay(data=self.ol_data)
        # wanem route to tgb is towards spoke appB but its hould go via hub appA.
        # So add route (route add -net <redacted-ip> gw <redacted-ip> netmask 255.255.255.0 dev eth1) and dele at the end
        self.step.genStep("Add route entry to send traffic towards HUB(ECVA) instead of ECVB")
        self.wanemsessions[0].execute("route add -net " + ".".join(self.tb_para['tgb-eth1'].split(".")[:-1]) + ".0" + " gw " + self.tb_para['ecva-wan0-ip'] + (" netmask 255.255.255.0 dev eth1"))
        self.step.genInfo("Wait 2-3 mins.")
        time.sleep(120)
        self.get_route_policies()
        self.add_route_policy()
        time.sleep(10)
        self.step.genInfo("Send icmp traffic from wanem to tgb")
        self.wanemsessions[0].execute("ping "+ self.tb_para['tgb-eth1'] + "  &")
        time.sleep(5)
        self.tgb_eth1 = self.tb_para['wanem-eth1'] #src ip is always tgb_eth1 ip so in this case modifiying it as wanem ip.
        #verify flows
        self.custom_verify_flows1()
        self.step.genInfo("wait for 60 sec, flow reclassification happens and it will choose overlay instead of added route policies")
        time.sleep(60)
        #verify flows
        self.custom_verify_flows2()
        self.wanemsessions[0].execute("killall -9 ping")
        self.step.genStep("Add route route policy for return traffic on ECVA Which is the work around given for this jira")
        self.add_route_policy_appA()
        time.sleep(10)
        self.wanemsessions[0].execute("ping "+ self.tb_para['tgb-eth1'] + "  &")
        time.sleep(5)
        #Verify flows
        self.custom_verify_flows3()
        self.step.genInfo("wait for 60 sec, traffic should not go via overlay")
        time.sleep(60)
        # Verify flows
        self.custom_verify_flows3()
        self.wanemsessions[0].execute("killall -9 ping")

    def custom_verify_flows1(self):
        self.route_lan_routing = None
        self.tx_action = self.rx_action = self.config_tx = self.req_appB_underlay_tunnel_name
        self.verifyFlowDetail(self.tb_para['tgb-eth1'], count=1, index=0, sp_index=1)
        self.tx_action = self.rx_action = 'Passthrough_' + self.drive_data['wan_labels'][0] + '_' + self.overlay_name
        self.config_tx = 'pass-through'
        self.route_lan_routing = "HAIRPIN1"
        self.verifyFlowDetail(self.tb_para['tgb-eth1'], count=2, index=0, sp_index=0)
        self.tx_action = self.rx_action = self.config_tx = self.req_appA_underlay_tunnel_name
        if self.beyond9530:
            self.config_tx = self.tunnel_overlay
        self.route_lan_routing = "HAIRPIN2"
        self.verifyFlowDetail(self.tb_para['tgb-eth1'], count=2, index=1, sp_index=0)

    def custom_verify_flows2(self):
        self.route_lan_routing = None
        self.tx_action = self.rx_action = self.config_tx = self.tunnel_overlay2
        if self.beyond9530:
            self.tx_action = self.rx_action = self.config_tx = self.req_appB_underlay_tunnel_name
        self.verifyFlowDetail(self.tb_para['tgb-eth1'], count=1, index=0, sp_index=1)
        if self.beyond9600:
            self.tx_action = self.rx_action = self.config_tx = 'pass-through-unshaped'
        else:
            self.tx_action = self.rx_action = 'Passthrough_' + self.drive_data['wan_labels'][0] + '_' + self.overlay_name
            self.config_tx = 'pass-through'

        self.route_lan_routing = "HAIRPIN1"
        self.verifyFlowDetail(self.tb_para['tgb-eth1'], count=2, index=0, sp_index=0)
        self.tx_action = self.rx_action = self.config_tx = self.tunnel_overlay
        if self.beyond9530:
            self.tx_action = self.rx_action = self.req_appA_underlay_tunnel_name
        self.route_lan_routing = "HAIRPIN2"
        self.verifyFlowDetail(self.tb_para['tgb-eth1'], count=2, index=1, sp_index=0)

    def custom_verify_flows3(self):
        self.route_lan_routing = None
        self.tx_action = self.rx_action = self.config_tx = self.req_appB_underlay_tunnel_name
        self.verifyFlowDetail(self.tb_para['tgb-eth1'], count=1, index=0, sp_index=1)
        self.tx_action = self.rx_action = self.config_tx =self.req_appA_passthrough_tunnel_name
        self.route_lan_routing = "HAIRPIN1"
        self.verifyFlowDetail(self.tb_para['tgb-eth1'], count=2, index=0, sp_index=0)
        self.tx_action = self.rx_action = self.config_tx = self.req_appA_underlay_tunnel_name
        self.route_lan_routing = "HAIRPIN2"
        self.verifyFlowDetail(self.tb_para['tgb-eth1'], count=2, index=1, sp_index=0)

    def delete_added_route_policies(self):
        self.step.genStep("Delete route policies.")
        data_to_post = {
            "map1":{
                "110":""
        }
        }
        appliancePostBySp(RestURL.ROUTE_MAP_DELETE, data_to_post, self.sps[1])
        data_to_post['map1']['120']=""
        appliancePostBySp(RestURL.ROUTE_MAP_DELETE, data_to_post, self.sps[0])

    def restoreAdd(self):
        self.step.genStep("remove added route policies from ECVA and ECVB")
        self.delete_added_route_policies()
        self.wanemsessions[0].execute("killall -9 ping")
        self.step.genStep("Delete added route entry to send traffic towards HUB(ECVA) instead of ECVB")
        #route del -net <redacted-ip> gw <redacted-ip> netmask 255.255.255.0 dev eth1
        self.wanemsessions[0].execute("route del -net " +".".join(self.tb_para['tgb-eth1'].split(".")[:-1])+".0" + " gw "+self.tb_para['ecva-wan0-ip']+(" netmask 255.255.255.0 dev eth1"))
