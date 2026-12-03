import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vrf_acl_group,
    pytest.mark.service_group,
    pytest.mark.test_tc25_ip_service_group_gap_in_range
]
class Test25IpServiceGroupGapInRange(SystemVrfAclGroupTemp, TestCase):
    """
    VXOA-61469: Testcase to verify service group behaviour when IP address has gaps in the range
    Author: mchavda
    Category/group: acl_group, service_group
    Feature: acl group
    Supported version: 9.1.x
    Testplan/Testcase numbers: ACL_Group_2_Testplan.xlsx/11
    Test steps:
    1. Configure address group gap in range
    2. Configure BIO with overlay ACL and verify tunnels are up.
    3. Send ping traffic and verify the src and dst address groups
    """

    def init(self):
        self.beyond9520 = compareApplianceVersion(self.allspsessions[0], (lab_credentials.get('ip_0441')))

    def test_tc25_ip_service_group_gap_in_range(self):
        self.configureAddressGroup(name=self.ag_name1, includedIps=[self.drive_data["ip_addr_gap_in_range"][0]])
        self.configureAddressGroup(name=self.ag_name2, includedIps=[self.drive_data["ip_addr_gap_in_range"][1]])
        self.configureServiceGroup(name=self.sg_name1, protocol=self.protocol_icmp, icmpTypes=[self.icmp_type_range[0]])
        time.sleep(70)
        BIOdetail = {'name': self.BIO1,
                       'wanPorts': {"primary": [self.MPLS1], "backup": []},
                       'boostTraffic': True,
                       'overlayFallbackOption': '1',
                       'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"], "localBreakout": {"primary": [self.INET1], "backup": []}},
                       'match': {"overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\""+self.acl_prio51+"\":"
                                               "{\"src_addrgrp_groups\":\""+self.ag_name1+"|"+self.ag_name2+"\","                                                     
                                               "\"src_srvcgrp_groups\":\""+self.sg_name1+"\","
                                               #"\"dst_srvcgrp_groups\":\""+self.sg_name1+"\","
                                               "\"protocol\":\"icmp\","
                                               "\"permit\":true,\"comment\":\"\"}}}},"
                                               "\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.createBIO_vrf(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
        self.verifyAddressGroup(self.ag_name1)
        self.verifyAddressGroup(self.ag_name2)
        time.sleep(100)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])
        time.sleep(20)

        if self.beyond9520:
            flow_map_name = {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name',
                             'value': 'Built-in Policy'}
            flow_priority_in_map = {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
                                    'value': 'Enforce Return Path'}
        else:
            flow_map_name = {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'}
            flow_priority_in_map = {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
                                    'value': 'default'}

        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map', 'value': 'default'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ul_ecvb_mpls_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ul_ecvb_mpls_tunnel},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Address Group', 'value': "unknown"},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Address Group', 'value': "unknown"},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group', 'value': self.sg_name1.lower()},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group', 'value': 'unknown'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_details))

        expected_flow_details2 = [
            flow_map_name,
            flow_priority_in_map,
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ul_ecva_mpls_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ul_ecva_mpls_tunnel},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Address Group', 'value': 'unknown'},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Address Group', 'value': 'unknown'},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group', 'value': self.sg_name1.lower()},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group', 'value': 'unknown'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details2))
