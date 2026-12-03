import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_app_express_te_1354_temp import AppExpressTe1354Temp

pytestmark = [
    pytest.mark.test_CFD_TE_1354_VXOA_75749_ping_qoe,
    pytest.mark.test_tc04_CFD_TE_1354_ping_qoe_breakout_via_zscaler_third_party_tunnels
]
class Test04CfdTe1354PingQoeBreakoutViaZscalerThirdPartyTunnels(AppExpressTe1354Temp, TestCase):
    """
    VXOA-78839: Ping QOE doesn't send ping packet from dual stack (DHCPv4 + SLAAC) interface - 4. Internet Traffic BreakOut using Third-Party tunnels.
    author: mchavda
    Category/group: Application classification
    Feature:AppExpress ping_qoe
    CFD: VXOA-75749 and TE-1354
    Supported version: 9.4.3.x+
    Steps:
    Step-1: Disassociate all appliances on zscaler association page
    Step-2: Subscribe zscaler config and verify the connectivity
    Step-3: Configure zscaler label as INET2
    Step-4: Configure zscaler tunnel settings to ipsec
    Step-5: Associate ECVB appliance to zscaler association
    Step-6: Update labels for lan0 and lan2 interface to NoLabel and Voice respectively on ECVB
    Step-7: Configure dhcpv4+slaac dual stack with fwmode statefull+snat for wan0 interface on ECVB
    Step-8: Create BIO with breakout locally and apply it on ECVB
    Step-9: Verify 2 Third party passthrough tunnel Up - Active on ECVB
    Step-10: Create app express group and apply it to ECVB
    Step-11: Verify app express group summary transport to breakout at zscaler(ThirdParty_Zscaler_INET2_Primary_Z1 AND Z2)
    Step-12: Add default route pointing to lan2 interface on TGB1
    Step-13: Verify ping traffic pointing application url
    Step-14: Send curl traffic using test4_curl_url.sh file and verify the Targeted QOE as Best Effort on appExpress summary page
    Step-15: Clean up all config in the teardown including zscaler config
    """

    def init(self):
        self.tp_zscaler_prim_z1 = "ThirdParty_Zscaler_{}_Primary_Z1".format(self.label_INET2)
        self.tp_zscaler_prim_z2 = "ThirdParty_Zscaler_{}_Primary_Z2".format(self.label_INET2)
        self.tp_zscaler_prim_z = "ThirdParty_Zscaler_{}_Primary_Z".format(self.label_INET2)
        self.ports = None
        self.tunnelSetting = {
            "admin": "up",
            "mode": "ipsec_ip",
            "autoMaxBandwidthEnabled": True,
            "ipSecSuiteB": "none",
            "presharedKey": "",
            "ikeAuthenticationAlgorithm": "sha1",
            "ikeEncryptionAlgorithm": "aes128",
            "ikePrf": "auto",
            "dhgroup": "2",
            "ikeLifetime": 1440,
            "dpdDelay": 10,
            "dpdRetry": 3,
            "idType": "ufqdn",
            "idStr": "",
            "exchangeMode": "aggressive",
            "ikeVersion": 1,
            "authenticationAlgorithm": "sha1",
            "encryptionAlgorithm": "null",
            "ipsecAntiReplayWindow": "1024",
            "lifebytes": 0,
            "lifetime": 480,
            "pfs": False,
            "pfsgroup": "14"
        }

    def test_tc04_CFD_TE_1354_ping_qoe_breakout_via_zscaler_third_party_tunnels(self):

        # self.step.genStep("First perform cleanup to avoid zscaler cloud side errors like entry already exists")
        # self.associate_appliance_to_zscaler(remove_all=True)
        # self.step.genInfo("Sleeping for Tunnels/Location to get Removed")
        # time.sleep(360)

        self.subscribe_zscaler(polling_interval=120)
        self.configure_zscaler(primary_labels=self.zscaler_primary_labels, tunnel_setting=self.tunnelSetting)
        self.update_deployment_profile(sp=self.spb, all_update=False, label_update=True, interfaces=["lan0", "lan2"],
                                       labels=[self.dep_labels[4], self.all_lan_labels[0]])
        self.config_dhcpv4_and_slaac_ips_on_wan_intf(self.spb, wan_intf='wan0', ipv4_label=self.label_INET2,
                                                     ipv6_label=self.label_MPLS1, fw_mode=self.fw_mode_statefull_snat)
        BIOdetail = {'name': self.BIO1,
                     "topology": {"topologyType": 1, "hubs": [], "useRegions": False, "externalHubs": []},
                     'wanPorts': {"primary": [self.MPLS1], "backup": []},
                     'boostTraffic': False,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["sp_zscaler", "local_breakout"],
                                        "localBreakout": {"primary": [self.INET2], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_" + self.BIO1 + "\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO1, sps=[self.spb])

        self.configure_zscaler_interface_tunnel_settings(label_list=[self.label_INET2], mode="ipsec")
        time.sleep(30)
        self.associate_appliance_to_zscaler(appliance_name_list=[self.spb['name']])

        overlay_data = self.get_overlay_configs()
        overlay_id = overlay_data[0]['id']
        self.create_app_express_group(name=self.app_group_name4, overlayId=overlay_id, src_loopback=self.label_Voice,
                                      eligibleTransportPaths=['Zscaler'], targetQoE="FAIR",
                                      appExpressApps=self.test4_apps, segement="Default")

        apply_app_exp_data4 = [{"nePk": self.ecvb_nepk, "appExpressGroupName": self.app_group_name4}]
        self.apply_app_express_groups(apply_app_exp_data4)
        self.verify_passthrough_tunnels_status(appliance_name=self.spb['name'], matchingAlias="ThirdParty",
                                               tunnel_name=self.tp_zscaler_prim_z1, expected_status="Up - Active")
        self.verify_passthrough_tunnels_status(appliance_name=self.spb['name'], matchingAlias="ThirdParty",
                                               tunnel_name=self.tp_zscaler_prim_z2, expected_status="Up - Active")

        self.src_sess2.execute("ip route del default via {} dev eth0".format(self.tb_params['MGMT0-GATEWAY']))
        self.src_sess2.execute("ip route add default via {} dev eth1".format(self.tb_params['ECVB-LAN2']))
        self.verify_app_express_group_summary(self.src_sess2, self.test4_urls, self.ecvb_nepk, self.test4_apps,
                                              self.tp_zscaler_prim_z1)
        self.src_sess2.execute("nohup ping -I eth1 {} &".format(self.ping_url_zoho))
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip2},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value':
                self.tp_zscaler_prim_z, 'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value':
                self.tp_zscaler_prim_z, 'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value':
                "{}".format(self.tp_zscaler_prim_z), 'verify_substring': True},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan2'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_domain=self.flow_ping_domain4, sp=self.spb,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        self.src_sess2.execute(
            "kill -9 `ps -ef | grep -e ping -e iperf -e curl -e openssl | grep -v color | awk '{print $2}'`")
        self.send_traffic(self.src_sess2, traffic_file=self.traffic_test4, itr=3)
        self.verify_app_express_group_state(self.src_sess2, self.traffic_test4, self.ecvb_nepk, self.test4_apps,
                                            self.app_group_name4, self.tp_zscaler_prim_z1, target_qoe="Fair")

    def tearDown(self):
        self.step.genStep("Teardown the testcase")
        try:
            self.associate_appliance_to_zscaler(remove_all=True)
            self.removeBIO()
            data = {
               "interfaces": [[], [], []],
               "tunnelSetting": self.tunnelSetting,
               "locationSetting": {
                  "authRequired": False,
                  "sslScanEnabled": False,
                  "xffForwardEnabled": False,
                  "ofwEnabled": False
               }
            }
            # self.removeAllInterfaceLabels(data)
            self.delete_zscaler_subsribtion()
            self.apply_app_express_groups([])
            self.delete_app_express_group("test4")
            self.config_static_ip_on_wan_intf(self.spb, self.tb_params['ECVB-WAN0'],
                                              self.tb_params['ECVB-WAN0-NEXTHOP'], wan_intf="wan0", version=4,
                                              label_id="")
            self.src_sess2.execute("ip route del default via {} dev eth1".format(self.tb_params['ECVB-LAN2']))
            self.src_sess2.execute("ip route add default via {} dev eth0".format(
                self.tb_params['MGMT0-GATEWAY']))
            self.src_sess2.execute(
                "kill -9 `ps -ef | grep -e ping -e iperf -e curl -e openssl | grep -v color | awk '{print $2}'`")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
