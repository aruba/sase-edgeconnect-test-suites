import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vrf_acl_group,
    pytest.mark.address_group,
    pytest.mark.test_tc04_overlapping_ip_address
]
class Test04OverlappingIpAddress(SystemVrfAclGroupTemp, TestCase):
    """
    VXOA-61455: Testcase to verify address groups with overlapping IP address
    Author: mchavda
    Category/group: acl_group, address_group
    Feature: acl group
    Supported version: 9.1.x
    Testplan/Testcase numbers: ACL_Group_2_Testplan.xlsx/18
    Test steps:
    1. Configure overlapping ip address group
    2. Configure BIO with overlay ACL and verify tunnels are up.
    3. Send ping traffic and verify the src and dst address groups
    """

    def test_tc04_overlapping_ip_address(self):
        self.configureAddressGroup(name=self.ag_name, includedIps=[self.dnat_dest_ip1, self.overlaping_ips[0]])
        self.configureAddressGroup(name=self.ag_name1, includedIps=[self.dnat_dest_ip1, self.overlaping_ips[1]])
        self.configureAddressGroup(name=self.ag_name2, includedIps=[self.dnat_dest_ip1, self.overlaping_ips[2]])
        self.configureAddressGroup(name=self.ag_name3, includedIps=[self.dnat_dest_ip1, self.overlaping_ips[3]])
        self.configureAddressGroup(name=self.ag_name4, includedIps=[self.dnat_dest_ip1, self.overlaping_ips[4]])
        self.configureAddressGroup(name=self.ag_name5, includedIps=[self.dnat_dest_ip2, self.overlaping_ips[5]])
        self.configureAddressGroup(name=self.ag_name6, includedIps=[self.dnat_dest_ip2, self.overlaping_ips[6]])
        self.configureAddressGroup(name=self.ag_name7, includedIps=[self.dnat_dest_ip2, self.overlaping_ips[7]])
        self.configureAddressGroup(name=self.ag_name8, includedIps=[self.dnat_dest_ip2, self.overlaping_ips[8]])
        self.configureAddressGroup(name=self.ag_name9, includedIps=[self.dnat_dest_ip2, self.overlaping_ips[9]])
        time.sleep(120)
        BIOdetail = {'name': self.BIO1,
                     'wanPorts': {"primary": [self.MPLS1], "backup": []},
                     'boostTraffic': False,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": [self.INET1], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"100\":{\"src_addrgrp_groups\":\""+self.ag_name+"\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.createBIO_vrf(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
        time.sleep(30)
        self.verifyAddressGroup(name=self.ag_name)
        self.verifyAddressGroup(name=self.ag_name1)
        self.verifyAddressGroup(name=self.ag_name2)
        self.verifyAddressGroup(name=self.ag_name3)
        self.verifyAddressGroup(name=self.ag_name4)
        self.verifyAddressGroup(name=self.ag_name5)
        self.verifyAddressGroup(name=self.ag_name6)
        self.verifyAddressGroup(name=self.ag_name7)
        self.verifyAddressGroup(name=self.ag_name8)
        self.verifyAddressGroup(name=self.ag_name9)

        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)', 'value': '20001 (ACL: 100)'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecvb_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecvb_tunnel},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Address Group', 'value': "{},{},{},{},{}".format(self.ag_name, self.ag_name1, self.ag_name2, self.ag_name3, self.ag_name4).lower()},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Address Group', 'value': "unknown"}]
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        self.abortTraffic()
        self.resetFlows()

        expected_flow_details1 = [{'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map', 'value': 'default'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ul_ecvb_mpls_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ul_ecvb_mpls_tunnel},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Address Group', 'value': "{},{},{},{},{}".format(self.ag_name5, self.ag_name6, self.ag_name7, self.ag_name8, self.ag_name9).lower()},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Address Group', 'value': "unknown"}]
        self.sendallTraffic(src=self.traffic_src2, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details1))
