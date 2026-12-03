import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_passthrough,
    pytest.mark.test_21_ipv6_wan_intf_2_ipv4_sub_intf_passthrough_traffic_fwmode_harden
]
class Test_21_ipv6_wan_intf_2_ipv4_sub_intf_passthrough_traffic_fwmode_harden(SystemVxoaIPv6SegmentationTemp,TestCase,):
    """
     VXOA-:wan0 interface with ipv6 address. Add a 2 sub-interface with ipv4 address with fwmode as harden
    Description: Verifying that the default Firewall setting is harden for wan0 interface and
    verify that the sub-interface is also harden.
    Ping the wan0 and wan0:1 from wanem and verify that ping fails
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1.Configure static ipv6 and 2 ipv4 alias sub interface.
        2.verify the fwmode is harden on the wan0 and wan0:1 interface.
        3.Configure alias interface on wnaem.
        4.Send the ping traffic and verify that ping fails.
        5.Send the traffic from TGA1 to TGB1 via overlay tunnel on harden interface
        6.Verify the flow details
        7.Verify the ping works
    """

    def setUp(self):
        self.init()
        self.step.genInfo("take a backup of the deployment profile")
        self.app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.deep_app1_deployment = copy.deepcopy(self.app1_deployment)
        self.app2_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.deep_app2_deployment = copy.deepcopy(self.app2_deployment)
        self.ecva_wan0_ipv6 = self.tb_params["ECVA-WAN0-V6"]
        self.mask = 24
        self.ifname = 'wan0'

        self.ecva_wan0_ipv6_next_hop = self.tb_params["ECVA-WAN0-V6-NEXTHOP"]

        self.mask_ipv6 = 64
        wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
        self.src_wanem_name = wanems[0]['name']
        self.label = "MPLS1"
        self.wanem1_sess = createWanemCliSession()
        self.sub_intf_id = "eth1.1"
        self.vlan = 1
        self.flow_ips = [self.tb_params["WANEM1-ETH1-V6"]]
        self.ecva_wan0_1_ipv4 = self.ipv4_intf_address[0]
        self.ecva_wan0_1_ipv4_next_hop = self.ipv4_intf_address[1]
        self.ecva_wan0_2_ipv4 = self.ipv4_intf_address_1[0]
        self.ecva_wan0_2_ipv4_next_hop = self.ipv4_intf_address_1[1]
        self.sub_intf_id_2 = "eth1.2"
        self.vlan_2 = 2
        self.flow_ips = [self.tb_params["WANEM1-ETH1-V6"]]
        self.flow_ips_1 = [self.tb_params["TGA1-ETH1"], self.tb_params["TGB1-ETH1"]]
        self.interfaces = [self.ifname]
        self.sub_interfaces = [
            {"phy_interface": "wan0",
             "vrf": "Default",
             "label": self.label,
             "fwmode": "Harden",
             "zone": "Default",
             "vlan": 0}]
        self.alias_intf_id = "1"
        self.alias_intf_id_2 = "2"
        self.BIOdetail = {'name': "Catchall",
                          'wanPorts': {"primary": ["1"], "backup": []},
                          'boostTraffic': True,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                             "localBreakout": {"primary": [], "backup": []}},
                          'match': {
                              "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        time.sleep(60)



    def test_21_ipv6_wan_intf_2_ipv4_sub_intf_passthrough_traffic_fwmode_harden(self):
        self.config_static_ip_on_wan_intf(self.sps[0], self.ecva_wan0_ipv6,self.mask_ipv6, self.ecva_wan0_ipv6_next_hop,
                                          self.app1_deployment,self.ifname)
        self.add_sub_interface(self.sps[0], self.ifname, self.ecva_wan0_1_ipv4, mask=self.mask,
                               wanNexthop=self.ecva_wan0_1_ipv4_next_hop, update_dep={}, zone_update=False)
        self.add_sub_interface(self.sps[0], self.ifname, self.ecva_wan0_2_ipv4, mask=self.mask,
                               wanNexthop=self.ecva_wan0_2_ipv4_next_hop, update_dep={}, zone_update=False)
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False, fwmode_update=True, fwmodes=['Harden'],
                                           interfaces=[self.interfaces[0]], sub_int_update=True,
                                           sub_interfaces=self.sub_interfaces, label_update=True, labels=[self.label])
        self.update_deployment_profile_vrf(sp=self.sps[1], all_update=False,
                                           interfaces=[self.interfaces[0]], label_update=True, labels=[self.label])

        time.sleep(60)
        self.verify_fw_mode_on_interface(self.sps[0], self.ifname, "Harden")
        self.verify_fw_mode_on_interface(self.sps[0], self.ifname, "Harden",
                                         intf_id=1)
        self.verify_fw_mode_on_interface(self.sps[0], self.ifname, "Harden",
                                         intf_id=2)
        self.config_alais_intf_on_tg_wanem(self.wanem1_sess, self.ecva_wan0_1_ipv4_next_hop, self.alias_intf_id,
                                           action="add")
        self.config_alais_intf_on_tg_wanem(self.wanem1_sess, self.ecva_wan0_2_ipv4_next_hop, self.alias_intf_id_2,
                                           action="add")
        #ping the wan0 and wan0:1 ip address
        self.sendallIPv6Traffic(src_type='wanem',dst_type='sp', src= self.src_wanem_name , dst=self.sps[0],
                                wanem_ip=self.flow_ips[0],ping_sp=True, dst_ip=self.ecva_wan0_ipv6)
        self.validate_ping_traffic(connection_expected=False)
        self.sendallTraffic(src_type='wanem', dst_type='sp', src=self.src_wanem_name, dst=self.sps[0],
                            wanem_ip=self.ecva_wan0_1_ipv4_next_hop, ping_sp=True, dst_ip=self.ecva_wan0_1_ipv4)
        self.validate_ping_traffic(connection_expected=False)
        self.step.genStep("Send traffic from TGA1 to TGB1 via overlay tunnel on harden interface")
        self.sendallTraffic(src_ip=self.flow_ips_1[0], dst_ip=self.flow_ips_1[1], src=self.tgs[0], dst=self.tgs[1])
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'to_SQA-AUTO24-ECVB_Catchall'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Rx Action',
             'value': 'to_SQA-AUTO24-ECVB_Catchall'
             }
        ]

        # verfiy flow details
        assert_true(self.verifyFlowDetail(src_ip=self.flow_ips_1[0], dst_ip=self.flow_ips_1[1], port="0", sp=self.sps[0],
                              multiple_details=True,
                              expected_flow_details=expected_flow_details))

        self.validate_ping_traffic()


    def tearDown(self):
            try:
                self.config_alais_intf_on_tg_wanem(self.wanem1_sess, self.ecva_wan0_1_ipv4_next_hop, self.alias_intf_id,
                                                   action="del")
                self.config_alais_intf_on_tg_wanem(self.wanem1_sess, self.ecva_wan0_2_ipv4_next_hop, self.alias_intf_id_2,
                                                   action="del")
                self.restore_deployment()
                appliancePostBySp(RestURL.DEPLOYMENT, self.deep_app2_deployment, self.sps[1])

            except Exception as e:
                self.step.genWarning("Exception: %s" % e)
            finally:
                self.removeBIO()
                self.abortTraffic(only_source=True)









