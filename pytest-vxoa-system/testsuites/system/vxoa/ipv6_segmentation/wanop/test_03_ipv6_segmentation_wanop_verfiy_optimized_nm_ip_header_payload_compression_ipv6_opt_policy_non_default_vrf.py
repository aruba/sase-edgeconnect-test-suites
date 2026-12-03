import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_wanop
]
class Test_03_ipv6_segmentation_wanop_verfiy_optimized_nm_ip_header_payload_compression_ipv6_opt_policy_non_default_vrf(SystemVxoaIPv6SegmentationTemp,TestCase):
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
        self.flow_ips = [self.tb_params["TGA1-ETH1"], self.tb_params["TGB1-ETH1"]]
        self.flow_ips_1 = [self.tb_params["TGA1-ETH1-V6"], self.tb_params["TGB1-ETH1-V6"]]
        self.app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.deep_app1_deployment = copy.deepcopy(self.app1_deployment)
        self.app2_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.deep_app2_deployment = copy.deepcopy(self.app2_deployment)
        self.ports = [5000, 9100]
        self.data = applianceGetBySp(RestURL.OPTIMIZATION_MAPS, self.sps[0])
        # self.deep_app1_opt_policy = copy.deepcopy(self.data)
        vrf_id = self.get_segment_id(segment=self.vrf[0])
        ipv6_1 = self.tb_params["TGA1-ETH1-V6"] + "/128"
        ipv6_2 = self.tb_params["TGB1-ETH1-V6"] + "/128"
        self.opt_rule = {'self': 1001, 'comment': '', 'gms_marked': False, 'match': {'0': {'self': 0, 'acl': '', 'src_ip': ipv6_1, 'dst_ip': ipv6_2,'src_vrf': vrf_id,'dst_vrf': vrf_id}}, 'set': {'0': {'self': 0, 'adv_options': {'wan_congestion_control': 2, 'wan_window_scale_factor': 8, 'slow_lan_threshold': 9, 'w2l_buf_max': 4000000, 'l2w_buf_max': 4000000, 'tcp_coalesce': 1, 'tcp_lan_opt': 1, 'tcp_rpol_override': 1, 'tcp_auto_reset': 0, 'tcp_mss_cap': 1, 'tcp_ibl': 0, 'tcp_e2efin': 1, 'tcp_slowlan_winpenalty': 0, 'tcp_persistdrop': 0, 'tcp_lanside_wsfclamp': 0, 'tcp_keepidle': 600, 'tcp_keepcnt': 8, 'tcp_keepintvl': 30}, 'header_ena': True, 'netmem_mode': 1, 'payload_ena': True, 'proxy_type': 'tcp-only'}}}
        self.prio = "1001"
        self.data['data']['map1']['prio'][self.prio] = self.opt_rule
        self.ifname="lan0"
        self.sub_interfaces = [
            {"phy_interface": "lan0",
             "vrf": self.vrf[0],
             "label": "",
             "fwmode": "",
             "zone": "Default",
             "vlan": 0}]
        self.sub_interfaces_1 = [
            {"phy_interface": "lan0",
             "vrf": self.vrf[0],
             "label": "",
             "fwmode": "",
             "zone": "Default",
             "vlan": 0}]

        self.app1_opt_policy={
              "options": {
                "merge": True,
                "activeMap": "map1",
                "templateApply": False
              },
              "data": {
                "map1": {
                  "prio": {
                    "10020": {
                      "match": {
                        "0": {
                          "acl": "",
                          "protocol": "tcp",
                          "either_port": "443"
                        }
                      },
                      "set": {
                        "0": {
                          "payload_ena": True,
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
                            "tcp_keepintvl": 30
                          }
                        }
                      },
                      "comment": "",
                      "gms_marked": False
                    },
                    "10070": {
                      "match": {
                        "0": {
                          "acl": "",
                          "protocol": "tcp",
                          "either_port": "9100"
                        }
                      },
                      "set": {
                        "0": {
                          "payload_ena": True,
                          "proxy_type": "tcp-only",
                          "netmem_mode": 1,
                          "header_ena": True,
                          "adv_options": {
                            "wan_congestion_control": 2,
                            "wan_window_scale_factor": 8,
                            "slow_lan_threshold": 9,
                            "w2l_buf_max": 256000,
                            "l2w_buf_max": 256000,
                            "tcp_coalesce": 1,
                            "tcp_lan_opt": 1,
                            "tcp_rpol_override": 1,
                            "tcp_auto_reset": 0,
                            "tcp_mss_cap": 1,
                            "tcp_ibl": 0,
                            "tcp_e2efin": 0,
                            "tcp_slowlan_winpenalty": 1,
                            "tcp_persistdrop": 120,
                            "tcp_lanside_wsfclamp": 0,
                            "tcp_keepidle": 600,
                            "tcp_keepcnt": 8,
                            "tcp_keepintvl": 30
                          }
                        }
                      },
                      "comment": "",
                      "gms_marked": False
                    },
                    "65535": {
                      "match": {
                        "0": {
                          "acl": ""
                        }
                      },
                      "set": {
                        "0": {
                          "payload_ena": True,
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
                            "tcp_keepintvl": 30
                          }
                        }
                      },
                      "comment": "",
                      "gms_marked": False
                    }
                  }
                }
              }
            }
        label_ids = self.get_label_ids(labels=self.labels_on_gms)
        self.label_dict = dict(zip(self.labels_on_gms, label_ids))


    def test_03_ipv6_segmentation_wanop_verfiy_optimized_nm_ip_header_payload_compression_ipv6_opt_policy_non_default_vrf(self):
        self.update_deployment_profile_vrf(sp=self.sps[0], only_vrf_update=True,
                                           interfaces=[self.ifname], vrfs=[self.vrf[0]])
        self.update_deployment_profile_vrf(sp=self.sps[0],all_update=False,only_vrf_update=True,vrfs=[self.vrf[0]],
                                           interfaces=[self.ifname],sub_int_update=True,
                                           sub_interfaces=self.sub_interfaces)
        self.update_deployment_profile_vrf(sp=self.sps[1], only_vrf_update=True,
                                           interfaces=[self.ifname], vrfs=[self.vrf[0]])
        self.update_deployment_profile_vrf(sp=self.sps[1],all_update=False,only_vrf_update=True,vrfs=[self.vrf[0]],
                                           interfaces=[self.ifname], sub_int_update=True,
                                           sub_interfaces=self.sub_interfaces_1)
        self.step.genStep("config opt policy")
        appliancePostBySp(RestURL.OPTIMIZATION_MAPS, self.data, self.sps[0])
        self.BIOdetail = {'name': "Catchall",
                          'wanPorts': {"primary": [self.label_dict["MPLS1"],self.label_dict["INET1"]], "backup": []},
                          'boostTraffic': True,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                             "localBreakout": {"primary": ["2"], "backup": []}},
                          'match': {
                              "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        # self.create_auto_opt_route_policies(self.sps[0])
        time.sleep(120)
        self.step.genStep("Send v6 traffic from TGA1 to TGB1 via overlay tunnel")
        self.sendallIPv6Traffic(src_type='tg', dst_type='tg', src=self.tgs[0], dst=self.tgs[1],
                                src_ip=self.flow_ips_1[0], udp_ports=[self.ports[0]], dst_ip=self.flow_ips_1[1]
                                , tcp_ports=[self.ports[1]])
        time.sleep(30)
        expected_flow_details = [
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Priority in Map',
             'value': self.prio
             },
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
             'value': 'Yes'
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
             'value': 'Yes'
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
             'value': 'Yes'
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
             'flow_field': 'Priority in Map',
             'value': '10070'
             },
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
             'value': 'Yes'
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
             'value': 'Yes'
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
             'value': 'Yes'
             }
        ]

        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], port="0",
                                  sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))

    def tearDown(self):
        try:
            self.restore_deployment(sp=self.sps[0])
            self.restore_deployment(sp=self.sps[1], deployment=self.deep_app2_deployment)
            self.abortv6Traffic()
            self.abortTraffic()
            self.step.genInfo("Waiting for internal subnets to get applied to appliances")
            time.sleep(60)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.removeBIO()
            appliancePostBySp(RestURL.OPTIMIZATION_MAPS, self.app1_opt_policy, self.sps[0])


