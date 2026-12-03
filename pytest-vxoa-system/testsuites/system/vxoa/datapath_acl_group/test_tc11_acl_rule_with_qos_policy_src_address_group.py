import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vrf_acl_group,
    pytest.mark.address_group,
    pytest.mark.test_tc11_acl_rule_with_qos_policy_src_address_group
]
class Test11AclRuleWithQosPolicySrcAddressGroup(SystemVrfAclGroupTemp, TestCase):
    """
    VXOA-61462: Testcase for qos policy - create ACL rules with source address groups as match criteria in IP/Subnet
    Author: mchavda
    Category/group: acl_group, address_group
    Feature: acl group
    Supported version: 9.1.x
    Testplan/Testcase numbers: ACL_Group_2_Testplan.xlsx/49
    Test steps:
    1. Configure address group with TGA1 IP as src address group
    2. Create default BIO
    3. Create ACL policy ACL1 with priority 51 and above configured src address group
    4. Verify ping traffic matches default QoS policy(20000) and default traffic class
    5. Configure QoS policy with priority 1111, above acl(ACL1) and realtime traffic class
    6. Verify ping traffic matches QoS policy(1111) and ACL policy(51)
    7. Set QoS policy set to default
    8. Verify ping traffic matches default QoS policy(20000) and default traffic class
    """
    def init(self):
        self.acl_data = {"src_addrgrp_groups": self.src_add_grp}

    def test_tc11_acl_rule_with_qos_policy_src_address_group(self):
        self.configureAddressGroup(name=self.src_add_grp, includedIps=[self.flow_src_ip1])  # self.flow_dst_ip1
        time.sleep(70)
        self.createBIO_vrf()
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
        self.addAclPolicy(self.sp1, acl_name=self.acl_name, priority=self.acl_prio51, data=self.acl_data)
        time.sleep(120)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])

        expected_flow_details1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecvb_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecvb_tunnel},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'Priority in Map', 'value': '{}'.format(self.def_qos_prio)},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'Traffic Class Configured',
             'value': '{}'.format(self.qos_default)},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'LAN DSCP Configured', 'value': 'trust-lan'},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'WAN DSCP Configured', 'value': 'be'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details1))

        expected_flow_details2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map', 'value': 'Enforce Overlay (Catchall)'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecva_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecva_tunnel},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'Priority in Map', 'value': '{}'.format(self.def_qos_prio)},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'Traffic Class Configured',
             'value': '{}'.format(self.qos_default)},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'LAN DSCP Configured', 'value': 'trust-lan'},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'WAN DSCP Configured', 'value': 'be'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details2))

        self.abortTraffic()
        self.addQoSPolicy(self.sp1, priority=self.qos_prio, acl_name=self.acl_name, traffic_class=self.qos_real_time)
        time.sleep(80)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])

        expected_flow_details3 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecvb_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecvb_tunnel},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.qos_prio, self.acl_prio51)},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'Traffic Class Configured',
             'value': '{}'.format(self.qos_real_time)},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'LAN DSCP Configured', 'value': 'trust-lan'},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'WAN DSCP Configured', 'value': 'trust-lan'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details3))

        expected_flow_details4 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': 'Enforce Overlay (Catchall)'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecva_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecva_tunnel},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'Priority in Map',
             'value': '{}'.format(self.def_qos_prio)},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'Traffic Class Configured',
             'value': '{}'.format(self.qos_default)},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'LAN DSCP Configured', 'value': 'trust-lan'},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'WAN DSCP Configured', 'value': 'be'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details4))

        self.abortTraffic()
        set_data = {'traffic_class': self.qos_default}
        self.updateQoSPolicy(self.sp1, priority=self.qos_prio, set_val=set_data)
        time.sleep(70)
        expected_flow_details5 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecvb_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecvb_tunnel},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.qos_prio, self.acl_prio51)},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'Traffic Class Configured',
             'value': '{}'.format(self.qos_default)},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'LAN DSCP Configured', 'value': 'trust-lan'},
            {'section': 'General', 'sub_section': 'QoS', 'flow_field': 'WAN DSCP Configured', 'value': 'trust-lan'}]
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details5))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details4))

    def after(self):
        self.deleteAclPolicy(self.sp1, acl_name=self.acl_name)
        self.deleteQoSPolicy(self.sp1, self.qos_prio)
