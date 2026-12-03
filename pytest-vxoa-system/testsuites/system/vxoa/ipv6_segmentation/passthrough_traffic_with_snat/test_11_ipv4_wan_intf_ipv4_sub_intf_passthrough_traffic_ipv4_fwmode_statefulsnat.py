import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_passthrough,
    pytest.mark.test_11_ipv4_wan_intf_ipv4_sub_intf_passthrough_traffic_ipv4_fwmode_statefulsnat
]
class Test_11_ipv4_wan_intf_ipv4_sub_intf_passthrough_traffic_ipv4_fwmode_statefulsnat(SystemVxoaIPv6SegmentationTemp,TestCase):
    """
    VXOA-:wan3 interface with ipv4 address. Add a sub-interface with ipv4 address with fwmode as stateful+snat
    Description: Verifying that the default Firewall setting is stateful+snat for wan3 interface and
    verify that the sub-interface is also stateful+snat.
    Ping the wan3 and wan3:1 from wanem and verify that ping fails
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1.Configure static ipv4 and ipv4 alias sub interface.
        2.verify the fwmode is stateful+snat on the wan3 and wan3:1 interface.
        3.Configure alias interface on wnaem.
        4.Send the ping traffic and verify that ping fails.
        5.send traffic from tga1 to wanem2 via passthrough tunnel on snat interface
        6.Verify the flow details for snat.
    """

    def setUp(self):
        self.init()
        self.step.genInfo("take a backup of the deployment profile")
        self.app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.deep_app1_deployment = copy.deepcopy(self.app1_deployment)
        self.ecva_wan3_ipv4 = self.tb_params["ECVA-WAN3"]
        self.mask = 24
        self.ifname = 'wan3'
        self.ecva_wan3_1_ipv4 = self.ipv4_intf_address[0]
        self.ecva_wan3_ipv4_next_hop =  self.tb_params["ECVA-WAN3-NEXTHOP"]
        self.ecva_wan3_1_ipv4_next_hop = self.ipv4_intf_address[1]
        self.src_wanem_name = "SQA-AUTO24-WANEM2"
        # tgs_name = [src_tgs_name]
        # tgs = createSpecificTgInfos(tgs_name, 'full')
        self.wanem1_sess = createWanemCliSession(index=1)
        self.sub_intf_id = "eth1.1"
        self.vlan = 1
        self.flow_ips = [self.tb_params["WANEM2-ETH1"]]
        self.flow_ips_1 = [self.tb_params["TGA1-ETH1"], self.ecva_wan3_1_ipv4_next_hop]
        self.interfaces = [self.ifname]
        self.sub_interfaces = [
                        {"phy_interface" : "wan3",
                         "vrf" : "Default",
                         "label" : "MPLS1",
                         "fwmode" : "statefulSNAT",
                         "zone" : "Default",
                         "vlan" : 0}]

        self.alias_intf_id = "1"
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




    def test_11_ipv4_wan_intf_ipv4_sub_intf_passthrough_traffic_ipv4_fwmode_statefulsnat(self):
        self.config_static_ip_on_wan_intf(self.sps[0], self.ecva_wan3_ipv4,self.mask, self.ecva_wan3_ipv4_next_hop,
                                          self.app1_deployment,self.ifname)
        self.add_sub_interface(self.sps[0], self.ifname, self.ecva_wan3_1_ipv4, mask=self.mask,
                            wanNexthop=self.ecva_wan3_1_ipv4_next_hop, update_dep={}, zone_update=False)
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False, fwmode_update=True, fwmodes=['StatefulSNAT'],
                                           interfaces=[self.interfaces[0]])
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False, fwmode_update=True, fwmodes=['StatefulSNAT'],
                                           interfaces=[self.interfaces[0]],label_update=True,labels=["MPLS1"],sub_int_update=True,
                                        sub_interfaces=self.sub_interfaces)
        time.sleep(60)
        self.verify_fw_mode_on_interface(self.sps[0], self.ifname, "StatefulSNAT")
        self.verify_fw_mode_on_interface(self.sps[0], self.ifname, "StatefulSNAT",
                                         intf_id=1)
        self.config_alais_intf_on_tg_wanem(self.wanem1_sess, self.ecva_wan3_1_ipv4_next_hop, self.alias_intf_id,
                                           action="add")
        # self.config_sub_int_on_tg_or_wanem(self.wanem1_sess, self.ecva_wan3_1_ipv4_next_hop, self.sub_intf_id,
        #                                    action="add", vlan=self.vlan)
        #ping the wan3 and wan3:1 ip address
        self.sendallTraffic(src_type='wanem',dst_type='sp', src= self.src_wanem_name , dst=self.sps[0],
                                wanem_ip=self.flow_ips[0],ping_sp=True, dst_ip=self.ecva_wan3_ipv4)
        self.validate_ping_traffic(connection_expected=False)
        self.sendallTraffic(src_type='wanem', dst_type='sp', src=self.src_wanem_name, dst=self.sps[0],
                            wanem_ip=self.ecva_wan3_1_ipv4_next_hop, ping_sp=True, dst_ip=self.ecva_wan3_1_ipv4)
        self.validate_ping_traffic(connection_expected=False)
        self.step.genStep("Send traffic from TGA1 to WANEM2 via passthrough tunnel on snat interface")
        self.sendallTraffic(src_ip=self.flow_ips_1[0], dst_ip=self.flow_ips_1[1], src=self.tgs[0],
                            dst=self.src_wanem_name, dst_type='wanem', wanem_ip=self.tb_params["WANEM1-MGMT0"])
        expected_flow_details = [
            {'section': 'NAT',
             'sub_section': 'WAN SNAT',
             'flow_field': 'NAT IP',
             'value': self.ecva_wan3_1_ipv4
             },
            {'section': 'NAT',
             'sub_section': 'WAN SNAT',
             'flow_field': 'Original IP',
             'value': self.flow_ips_1[0]
             }
        ]

        # verfiy flow details
        assert_true(self.verifyFlowDetail(src_ip=self.flow_ips_1[0], dst_ip=self.flow_ips_1[1], port="0", sp=self.sps[0],
                              multiple_details=True,
                              expected_flow_details=expected_flow_details))

        self.validate_ping_traffic()




    def tearDown(self):
        try:
            self.config_alais_intf_on_tg_wanem(self.wanem1_sess, self.ecva_wan3_1_ipv4_next_hop, self.alias_intf_id,
                                               action="del")
            # self.config_sub_int_on_tg_or_wanem(self.wanem1_sess, self.ecva_wan3_1_ipv4_next_hop, self.sub_intf_id,
            #                                    action="del", vlan=self.vlan)
            self.restore_deployment()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.removeBIO()
            self.abortTraffic(only_source=True)




