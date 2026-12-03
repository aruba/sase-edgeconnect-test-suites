import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_app_express_te_1354_temp import AppExpressTe1354Temp

pytestmark = [
    pytest.mark.test_CFD_TE_1354_VXOA_75749_ping_qoe,
    pytest.mark.test_tc01_CFD_TE_1354_ping_qoe_breakout_locally
]
class Test01CfdTe1354PingQoeBreakoutLocally(AppExpressTe1354Temp, TestCase):
    """
    VXOA-78836: Ping QOE doesn't send ping packet from dual stack (DHCPv4 + SLAAC) interface - 1. Internet Traffic BreakOut Locally from Branch.
    author: mchavda
    Category/group: Application classification
    Feature:AppExpress ping_qoe
    CFD: VXOA-75749 and TE-1354
    Supported version: 9.4.3.x+
    Steps:
    Step-1: Update label for lan2 interface to Voice on ECVB
    Step-2: Configure dhcpv4_slaac dual stack for wan0 interface on ECVB
    Step-3: Configure peer priority to 5 with peer as ECVA on ECVB
    Step-4: Add default subnet for wan0:1 interface with metric 40 on ECVB
    Step-5: Create BIO with breakout locally and apply it on ECVB
    Step-6: Verify Passthrough tunnel status for INET2 label interface
    Step-7: Create app express group and apply it to ECVB
    Step-8: Verify app express group summary transport to Passthrough_INET2_Catchall
    Step-9: Add default route pointing to lan2 interface on TGB1
    Step-10: Verify ping traffic pointing application url
    Step-11: Send curl traffic using test1_curl_url.sh file and verify the Targeted QOE as Good on appExpress summary page
    Step-12: Clean up all config in the teardown
    """

    def init(self):
        self.ecvb_pt_inet2_catchall = "Passthrough_{}_{}".format(self.label_INET2, self.BIO1)
        self.ports = None

    def test_tc01_CFD_TE_1354_ping_qoe_breakout_locally(self):
        self.update_deployment_profile(sp=self.spb, all_update=False, label_update=True, interfaces=["lan0", "lan2"],
                                       labels=[self.dep_labels[4], self.all_lan_labels[0]])
        self.config_dhcpv4_and_slaac_ips_on_wan_intf(self.spb, wan_intf='wan0', ipv4_label=self.label_INET2,
                                                     ipv6_label=self.label_MPLS1,
                                                     fw_mode=self.fw_mode_statefull_snat)
        peer_prio_data = {self.spa["name"]: {"priority": 5, "metric": 0}}
        self.config_peer_priority(self.spb, peer_data=peer_prio_data)

        self.add_subnet(self.spb, self.default_subnet, self.ecvb_wan0_nexthop, "default", metric=40)

        BIOdetail = {'name': self.BIO1,
                     "topology": {"topologyType": 1, "hubs": [], "useRegions": False, "externalHubs": []},
                     'wanPorts': {"primary": [self.MPLS1, self.INET1], "backup": []},
                     'boostTraffic': False,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                        "localBreakout": {"primary": [self.INET2, self.INET1], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_"+self.BIO1+"\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO1, sps=[self.spa, self.spb])
        self.verify_passthrough_tunnels_status(appliance_name=self.spb['name'], limit="20",
                                               tunnel_name=self.ecvb_pt_inet2_catchall, expected_status="Up - Active")

        overlay_data = self.get_overlay_configs()
        overlay_id = overlay_data[0]['id']
        self.create_app_express_group(name=self.app_group_name1, overlayId=overlay_id, src_loopback=self.label_Voice,
                                      eligibleTransportPaths=['local_breakout'], targetQoE=self.qoe_good.upper(),
                                      appExpressApps=self.test1_apps, segement="Default")

        apply_app_exp_data1 = [{"nePk": self.ecvb_nepk, "appExpressGroupName": self.app_group_name1}]
        self.apply_app_express_groups(apply_app_exp_data1)
        time.sleep(30)
        self.verify_app_express_group_summary(self.src_sess2, self.test1_urls, self.ecvb_nepk, self.test1_apps,
                                              self.ecvb_pt_inet2_catchall)

        self.src_sess2.execute("ip route del default via {} dev eth0".format(self.tb_params['MGMT0-GATEWAY']))
        self.src_sess2.execute("ip route add default via {} dev eth1".format(self.tb_params['ECVB-LAN2']))
        self.src_sess2.execute("nohup ping -I eth1 {} &".format(self.ping_url_atlassian))
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip2},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value':
                self.ecvb_pt_inet2_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value':
                self.ecvb_pt_inet2_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value':
                "{} ({},wan0:1)".format(self.ecvb_pt_inet2_catchall, self.ecvb_wan0_nexthop)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan2'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_domain=self.flow_ping_domain1, sp=self.spb,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        self.src_sess2.execute(
            "kill -9 `ps -ef | grep -e ping -e iperf -e curl -e openssl | grep -v color | awk '{print $2}'`")
        # # self.send_wget_traffic(self.src_sess2, "https://www.box.com", itr=50)
        self.send_traffic(self.src_sess2, traffic_file=self.traffic_test1, itr=3)
        self.verify_app_express_group_state(self.src_sess2, self.traffic_test1, self.ecvb_nepk, self.test1_apps,
                                            self.app_group_name1, self.ecvb_pt_inet2_catchall)

    def tearDown(self):
        self.step.genStep("Teardown the testcase")
        try:
            self.apply_app_express_groups([])
            self.removeBIO()
            self.delete_app_express_group("test1")
            self.remove_peer_priority([self.spb, self.spc])
            self.config_static_ip_on_wan_intf(self.spb, (lab_credentials.get('ip_0722')), (lab_credentials.get('ip_0721')), wan_intf="wan0",
                                              version=4, label_id="")
            self.src_sess2.execute("ip route del default via {} dev eth1".format(self.tb_params['ECVB-LAN2']))
            self.src_sess2.execute("ip route add default via {} dev eth0".format(
                self.tb_params['MGMT0-GATEWAY']))
            self.del_subnets(self.spb)
            self.src_sess2.execute(
                "kill -9 `ps -ef | grep -e ping -e iperf -e curl -e openssl | grep -v color | awk '{print $2}'`")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
