import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_wanop
]
class Test_02_ipv6_segmentation_wanop_verfiy_optimized_nm_ip_header_payload_compression_non_default_opt_policy(SystemVxoaIPv6SegmentationTemp,TestCase):
    """
    VXOA-:Verify wanop IPv4 and IPv6 traffic is optimized for NM, IP header, payload compression and TCP acceleration and SSL protocol,
    Description:IPv4 and IPv6 traffic is optimized for NM, IP header, payload compression and TCP acceleration and SSL protocol
    Supported Version:<redacted-ip>+
    author: Jkumar

    steps:
        1.  Verify default internal v6 subnets.
        2. Add new subnets with segments all
        3. delete Added new subnets with segments all
        4. Add new subnets with segments default
        5. Add new subnets with segments non default segment
        6. remove ubnets with segments non default segment

    """

    def setUp(self):
        self.init()
        self.step.genStep("Get the internal subnets in gms config")
        self.flow_ips = [self.tb_params["TGA1-ETH1"], self.tb_params["TGB1-ETH1"]]
        self.flow_ips_1 = [self.tb_params["TGA1-ETH1-V6"], self.tb_params["TGB1-ETH1-V6"]]
        self.ports = [5000, 9100]
        self.data = applianceGetBySp(RestURL.OPTIMIZATION_MAPS, self.sps[0])
        self.deep_app1_opt_policy = copy.deepcopy(self.data)
        label_ids = self.get_label_ids(labels=self.labels_on_gms)
        self.label_dict = dict(zip(self.labels_on_gms, label_ids))


    def test_02_ipv6_segmentation_wanop_verfiy_optimized_nm_ip_header_payload_compression_non_default_opt_policy(self):
        self.BIOdetail = {'name': "Catchall",
                          'wanPorts': {"primary": [self.label_dict["MPLS1"],self.label_dict["INET1"]], "backup": []},
                          'boostTraffic': True,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                             "localBreakout": {"primary": [], "backup": []}},
                          'match': {
                              "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        self.create_auto_opt_route_policies(self.sps[0])
        time.sleep(120)
        self.step.genStep("Send v6 traffic from TGA1 to TGB1 via overlay tunnel")
        self.sendallIPv6Traffic(src_type='tg', dst_type='tg', src=self.tgs[0], dst=self.tgs[1],
                                src_ip=self.flow_ips_1[0], udp_ports=[self.ports[0]], dst_ip=self.flow_ips_1[1]
                                , tcp_ports=[self.ports[1]])
        expected_flow_details = [
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'TCP Acceleration Status',
             'value': 'Yes'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Network Memory',
             'value': 'Balanced'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Header Compression',
             'value': 'No'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Payload Compression',
             'value': 'Yes'
             }
        ]

        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips_1[0], dst_ip=self.flow_ips_1[1], port=self.ports[1], sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))

        expected_flow_details = [
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'TCP Acceleration Status',
             'value': 'No'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Network Memory',
             'value': 'Balanced'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Header Compression',
             'value': 'Yes'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Payload Compression',
             'value': 'No'
             }
        ]

        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips_1[0], dst_ip=self.flow_ips_1[1], port=self.ports[0],
                                  sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))

        expected_flow_details = [
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'TCP Acceleration Status',
             'value': 'No'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Network Memory',
             'value': 'Balanced'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Header Compression',
             'value': 'Yes'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Payload Compression',
             'value': 'No'
             }
        ]

        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips_1[0], dst_ip=self.flow_ips_1[1], port="0",
                                  sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))
        self.abortv6Traffic()
        #ipv4
        self.step.genStep("Send v4 traffic from TGA1 to TGB1 via overlay tunnel ")
        self.sendallTraffic(src_type='tg', dst_type='tg', src=self.tgs[0], dst=self.tgs[1],
                                src_ip=self.flow_ips[0], udp_ports=[self.ports[0]], dst_ip=self.flow_ips[1]
                                , tcp_ports=[self.ports[1]])
        expected_flow_details = [
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'TCP Acceleration Status',
             'value': 'Yes'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Network Memory',
             'value': 'Balanced'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Header Compression',
             'value': 'No'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Payload Compression',
             'value': 'Yes'
             }
        ]

        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], port=self.ports[1],
                                  sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))

        expected_flow_details = [
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'TCP Acceleration Status',
             'value': 'No'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Network Memory',
             'value': 'Balanced'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Header Compression',
             'value': 'Yes'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Payload Compression',
             'value': 'No'
             }
        ]

        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], port=self.ports[0],
                                  sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))

        expected_flow_details = [
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'TCP Acceleration Status',
             'value': 'No'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Network Memory',
             'value': 'Balanced'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Header Compression',
             'value': 'Yes'
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Payload Compression',
             'value': 'No'
             }
        ]

        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], port="0",
                                  sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))

    def tearDown(self):
        try:
            appliancePostBySp(RestURL.OPTIMIZATION_MAPS, self.deep_app1_opt_policy, self.sps[0])
            self.abortv6Traffic()
            self.abortTraffic()
            self.step.genInfo("Waiting for internal subnets to get applied to appliances")
            time.sleep(60)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:

            self.removeBIO()

    def create_auto_opt_route_policies(self, spa):
        '''
        Adds a rule to map1,
        select protocol ICMP, TCP,UDP
        :return:
        '''
        self.step.genStep("post data to add new map1 to optimization policy")
        data_to_post = {"options": {"activeMap": "map1"}, "data": {"map1": {"prio":
                                                                                {"10020": {"comment": "", "set": {
                                                                                    "0": {"payload_ena": True,
                                                                                          "proxy_type": "ssl",
                                                                                          "netmem_mode": 1,
                                                                                          "header_ena": True,
                                                                                          "adv_options": {
                                                                                              "wan_congestion_control": 2,
                                                                                              "wan_window_scale_factor": 8,
                                                                                              "slow_lan_threshold": 9,
                                                                                              "w2l_buf_max": 4000000,
                                                                                              "l2w_buf_max": 4000000,
                                                                                              "tcp_coalesce": 1,
                                                                                              "tcp_lan_opt": 1,
                                                                                              "tcp_rpol_override": 1,
                                                                                              "tcp_auto_reset": 0,
                                                                                              "tcp_mss_cap": 1,
                                                                                              "tcp_ibl": 0,
                                                                                              "tcp_e2efin": 1,
                                                                                              "tcp_slowlan_winpenalty": 1,
                                                                                              "tcp_persistdrop": 120,
                                                                                              "tcp_lanside_wsfclamp": 0,
                                                                                              "tcp_keepidle": 600,
                                                                                              "tcp_keepcnt": 8,
                                                                                              "tcp_keepintvl": 30}}},
                                                                                           "match": {"0": {"acl": "",
                                                                                                           "protocol": "tcp",
                                                                                                           "either_port": "443"}}},
                                                                                 "10070": {"comment": "", "set": {
                                                                                     "0": {"payload_ena": True,
                                                                                           "proxy_type": "tcp-only",
                                                                                           "netmem_mode": 1,
                                                                                           "header_ena": False,
                                                                                           "adv_options": {
                                                                                               "wan_congestion_control": 2,
                                                                                               "wan_window_scale_factor": 8,
                                                                                               "slow_lan_threshold": 9,
                                                                                               "w2l_buf_max": 4000000,
                                                                                               "l2w_buf_max": 4000000,
                                                                                               "tcp_coalesce": 1,
                                                                                               "tcp_lan_opt": 1,
                                                                                               "tcp_rpol_override": 1,
                                                                                               "tcp_auto_reset": 0,
                                                                                               "tcp_mss_cap": 1,
                                                                                               "tcp_ibl": 0,
                                                                                               "tcp_e2efin": 1,
                                                                                               "tcp_slowlan_winpenalty": 1,
                                                                                               "tcp_persistdrop": 120,
                                                                                               "tcp_lanside_wsfclamp": 0,
                                                                                               "tcp_keepidle": 600,
                                                                                               "tcp_keepcnt": 8,
                                                                                               "tcp_keepintvl": 30}}},
                                                                                           "match": {"0": {"acl": "",
                                                                                                           "protocol": "tcp",
                                                                                                           "either_port": "9100"}}},
                                                                                 "65535": {"comment": "", "set": {
                                                                                     "0": {"payload_ena": False,
                                                                                           "proxy_type": "tcp-only",
                                                                                           "netmem_mode": 1,
                                                                                           "header_ena": True,
                                                                                           "adv_options": {
                                                                                               "wan_congestion_control": 2,
                                                                                               "wan_window_scale_factor": 8,
                                                                                               "slow_lan_threshold": 9,
                                                                                               "w2l_buf_max": 4000000,
                                                                                               "l2w_buf_max": 4000000,
                                                                                               "tcp_coalesce": 1,
                                                                                               "tcp_mss_cap": 1,
                                                                                               "tcp_lan_opt": 1,
                                                                                               "tcp_rpol_override": 1,
                                                                                               "tcp_auto_reset": 0,
                                                                                               "tcp_ibl": 0,
                                                                                               "tcp_e2efin": 1,
                                                                                               "tcp_slowlan_winpenalty": 1,
                                                                                               "tcp_lanside_wsfclamp": 0,
                                                                                               "tcp_persistdrop": 120,
                                                                                               "tcp_keepintvl": 30,
                                                                                               "tcp_keepcnt": 8,
                                                                                               "tcp_keepidle": 600}}},
                                                                                           "match": {"0": {"acl": ""}}}
                                                                                 }}}}
        appliancePostBySp(RestURL.OPTIMIZATION_MAPS, data_to_post, spa)

