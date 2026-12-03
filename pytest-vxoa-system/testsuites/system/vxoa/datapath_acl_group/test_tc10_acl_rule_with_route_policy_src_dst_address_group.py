import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vrf_acl_group,
    pytest.mark.address_group,
    pytest.mark.test_tc10_acl_rule_with_route_policy_src_dst_address_group
]
class Test10AclRuleWithRoutePolicySrcDstAddressGroup(SystemVrfAclGroupTemp, TestCase):
    """
    VXOA-61461: Testcase for route policy - create ACL rules with source and destination address groups as match criteria in IP/Subnet
    Author: mchavda
    Category/group: acl_group, address_group
    Feature: acl group
    Supported version: 9.1.x
    Testplan/Testcase numbers: ACL_Group_2_Testplan.xlsx/21,35
    Test steps:
    1. Configure two address group with TGA1 IP as src address group and TGB1 IP as dst address group
    2. Create default BIO
    3. Create ACL policy ACL1 with priority 51 and above configured src address group and dst address group
    4. Create route policy map1 with priority 1111 and above acl policy ACL1
    5. Verify ping traffic match configure route policy and acl policy
    6. Deny ACL policy traffic should go with default route policy(20001) and acl policy(1000)
    7. Allow ACL policy traffic should match configure route policy and acl policy
    """
    def init(self):
        self.acl_data = {"src_addrgrp_groups": self.src_add_grp, "dst_addrgrp_groups": self.dst_add_grp}

    def test_tc10_acl_rule_with_route_policy_src_dst_address_group(self):
        self.configureAddressGroup(name=self.src_add_grp, includedIps=[self.flow_src_ip1])  # self.flow_src_ip1
        self.configureAddressGroup(name=self.dst_add_grp, includedIps=[self.flow_dst_ip1])  # self.flow_dst_ip1
        time.sleep(70)
        self.createBIO_vrf()
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
        self.addAclPolicy(self.sp1, acl_name=self.acl_name, priority=self.acl_prio51, data=self.acl_data)
        time.sleep(60)
        self.addRoutePolicy(self.sp1, self.route_map_prio)
        time.sleep(80)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])

        expected_flow_details1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)', 'value': '{} (ACL: {})'.format(self.route_map_prio, self.acl_prio51)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecvb_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecvb_tunnel}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details1))

        expected_flow_details2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map', 'value': 'Enforce Overlay (Catchall)'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecva_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecva_tunnel }]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details2))

        self.abortTraffic()
        time.sleep(30)
        self.updateAclPolicy(self.sp1, acl_name=self.acl_name, priority=self.acl_prio51, data={"permit": False})
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])

        expected_flow_details3 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)', 'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecvb_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecvb_tunnel}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details3))

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details2))

        self.abortTraffic()
        time.sleep(30)
        self.updateAclPolicy(self.sp1, acl_name=self.acl_name, priority=self.acl_prio51, data={"permit": True})
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details1))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details2))

        self.abortTraffic()
        time.sleep(30)
        self.deleteAclPolicy(self.sp1, acl_name=self.acl_name)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details3))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details2))

    def after(self):
        self.deleteRoutePolicy(self.sp1, self.route_map_prio)
        self.deleteAclPolicy(self.sp1, acl_name=self.acl_name)
