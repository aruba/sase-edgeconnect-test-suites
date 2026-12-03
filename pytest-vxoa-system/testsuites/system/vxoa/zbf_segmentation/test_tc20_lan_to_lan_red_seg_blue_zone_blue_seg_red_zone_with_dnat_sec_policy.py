import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf,
    pytest.mark.test_tc20_lan_to_lan_red_seg_blue_zone_blue_seg_red_zone_with_dnat_sec_policy
]
class TestTc20LanToLanRedSegBlueZoneBlueSegRedZoneWithDnatSecPolicy(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-56397: Testcase for inter vrf with Red segment Blue zone one side and Blue segment red Zone other side with Inter segment DNAT rule and Security policy.
    Features: VRF, ZBF, Firewall, Security policy
    author: Anil Rao
    """

    def init(self):
        self.interfaces_1 = [self.apply_vrf_interface2] #lan1
        self.interfaces_2 = [self.apply_vrf_interface3] #lan2
        self.zones = [self.blue_zone, self.red_zone]
        self.vrfs_1 = [self.red_segment]
        self.vrfs_2 = [self.blue_segment]
        self.src_segment = self.vrfs_1[0]
        self.dst_segment = self.vrfs_2[0]

    def test_tc20_lan_to_lan_red_seg_blue_zone_blue_seg_red_zone_with_dnat_sec_policy(self):
        self.add_zones(self.zones)
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_1, vrfs=self.vrfs_1, zones=[self.zones[0]])
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_2, vrfs=self.vrfs_2, zones=[self.zones[1]])

        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': src_seg
            },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': dst_seg
            },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'DNAT Rule ID',
             'value': self.dnat_rule_id[0]
            },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'NATed Source IP',
             'value': self.snat_ip[5]
            },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'NAT IP',
             'value': self.snat_ip[5]
            }]

        self.step.genInfo("Verify that no traffic flows without DNAT rule and Security policy")
        self.sendallTraffic(src=self.traffic_src2, dst=self.traffic_dst6, ping=True, tcp_ports=[], udp_ports=[])
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_ip=self.flow_dst_ip6, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_details))
        self.abortTraffic()
        self.resetFlows()

        self.step.genInfo("Adding DNAT rule")
        self.addIntersegment_DNAT(src_segment=self.src_segment, dst_segment=self.dst_segment, dst_ip=self.dnat_dest_ip6)

        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[1])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[1] + " (" + str(dst_zone_id) + ")"
        map_name = self.zones[0] + " to " + self.zones[1] + " (" + str(src_zone_id) + "_" + str(dst_zone_id) + ")"

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Source Zone',
             'value': src_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Dest Zone',
             'value': dst_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Deny'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Reason',
             'value': 'Implicit Policy'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': src_seg
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': dst_seg
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'DNAT Rule ID',
             'value': self.dnat_rule_id[0]
             }
        ]

        self.step.genInfo("Verify that no traffic flows without Security policy")
        self.sendallTraffic(src=self.traffic_src2, dst=self.traffic_dst6, ping=True, tcp_ports=[], udp_ports=[])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_ip=self.flow_dst_ip6, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_details))
        self.abortTraffic()
        self.resetFlows()

        self.step.genInfo("Adding Security Policy")
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[1], src_segment=self.vrfs_1[0], dst_segment=self.vrfs_2[0], action="allow")

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': src_seg
            },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': dst_seg
            },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'DNAT Rule ID',
             'value': self.dnat_rule_id[0]
            },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'NATed Source IP',
             'value': self.snat_ip[5]
            },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'NAT IP',
             'value': self.snat_ip[5]
            }]

        self.step.genInfo("Verify that traffic flows after adding DNAT rule and Security policy")
        self.sendallTraffic(src=self.traffic_src2, dst=self.traffic_dst6, ping=True, tcp_ports=[], udp_ports=[])

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_ip=self.flow_dst_ip6, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_details))

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Reason',
             'value': 'Policy'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Source Zone',
             'value': src_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Dest Zone',
             'value': dst_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Map Name',
             'value': map_name
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Priority in Map',
             'value': self.dnat_rule_id[0]
             }]

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_ip=self.flow_dst_ip6, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[1], src_segment=self.vrfs_1[0],
                                       dst_segment=self.vrfs_2[0], action="deny")
            self.deleteIntersegment_DNAT(segment=self.src_segment)
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)