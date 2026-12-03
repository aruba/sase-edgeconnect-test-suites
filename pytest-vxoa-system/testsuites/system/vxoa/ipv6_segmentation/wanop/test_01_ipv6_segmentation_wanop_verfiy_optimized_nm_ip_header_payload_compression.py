import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_wanop,
    pytest.mark.test_01_ipv6_segmentation_wanop_verfiy_optimized_nm_ip_header_payload_compression
]
class Test_01_ipv6_segmentation_wanop_verfiy_optimized_nm_ip_header_payload_compression(SystemVxoaIPv6SegmentationTemp,TestCase):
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
        label_ids = self.get_label_ids(labels=self.labels_on_gms)
        self.label_dict = dict(zip(self.labels_on_gms,label_ids))


    def test_01_ipv6_segmentation_wanop_verfiy_optimized_nm_ip_header_payload_compression(self):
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
            self.abortv6Traffic()
            self.abortTraffic()
            self.step.genInfo("Waiting for internal subnets to get applied to appliances")
            time.sleep(60)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:

            self.removeBIO()

