import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vrf_acl_group,
    pytest.mark.service_group,
    pytest.mark.test_tc33_icmp_type_check
]
class Test33IcmpTypeCheck(SystemVrfAclGroupTemp, TestCase):
    """
    VXOA-61477: Testcase to verify ICMP type with serivce group
    Author: mchavda
    Category/group: acl_group, service_group
    Feature: acl group
    Supported version: 9.1.x
    Testplan/Testcase numbers: ACL_Group_2_Testplan.xlsx/4
    Test steps:
    1. Configure 4 service group with each group has different icmp type(request-8, reply-0, dst unreachable-3, redirect-5)
    2. Create default VRF BIO
    3. Send traffic using hping with icmp type option - 8
    4. Verify traffic, src service group matches icmp request
    5. reset all flows
    6. Send traffic using hping with icmp type option - 0
    7. Verify traffic, src service group matches icmp request
    8. reset all flows
    9. Send traffic using hping with icmp type option - 3
    10. Verify traffic, src service group matches icmp request
    11. reset all flows
    12. Send traffic using hping with icmp type option - 5
    13. Verify traffic, src service group matches icmp request
    14. reset all flows
    """
    def test_tc33_icmp_type_check(self):
        self.configureServiceGroup(name=self.sg_name1+"_request", protocol=self.protocol_icmp, icmpTypes=[self.icmp_request])
        self.configureServiceGroup(name=self.sg_name2+"_reply", protocol=self.protocol_icmp, icmpTypes=[self.icmp_reply])
        self.configureServiceGroup(name=self.sg_name3+"_dst_unreachable", protocol=self.protocol_icmp, icmpTypes=[self.icmp_dst_unreach])
        self.configureServiceGroup(name=self.sg_name4+"_redirect", protocol=self.protocol_icmp, icmpTypes=[self.icmp_redirect])

        self.createBIO_vrf()
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
        time.sleep(30)
        self.sendTraffic(src=self.traffic_src1, dst=self.flow_dst_ip1, ping=False, hping=True, icmp_type=int(self.icmp_request))
        expected_flow_details1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action',
             'value': self.ol_ecvb_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
             'value': self.ol_ecvb_tunnel},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group',
             'value': self.sg_name1.lower()+"_request"},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group',
             'value': "unknown"}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details1))

        expected_flow_details2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': 'Enforce Overlay ({})'.format(self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action',
             'value': self.ol_ecva_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
             'value': self.ol_ecva_tunnel},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group',
             'value': self.sg_name2.lower()+"_reply"},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group',
             'value': 'unknown'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details2))

        time.sleep(10)
        self.resetFlows()
        time.sleep(10)
        self.sendTraffic(src=self.traffic_src1, dst=self.flow_dst_ip1, ping=False, hping=True, icmp_type=int(self.icmp_reply))
        expected_flow_details3 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action',
             'value': self.ol_ecvb_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
             'value': 'None'},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group',
             'value': self.sg_name2.lower() + "_reply"},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group',
             'value': 'unknown'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details3))

        expected_flow_details4 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
             'value': self.ol_ecva_tunnel},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group',
             'value': 'unknown'},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group',
             'value': 'unknown'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details4))

        time.sleep(10)
        self.resetFlows()
        time.sleep(10)
        self.sendTraffic(src=self.traffic_src1, dst=self.flow_dst_ip1, ping=False, hping=True, icmp_type=int(self.icmp_dst_unreach))
        expected_flow_details5 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action',
             'value': self.ol_ecvb_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
             'value': 'None'},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group',
             'value': self.sg_name3.lower()+"_dst_unreachable"},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group',
             'value': 'unknown'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details5))

        expected_flow_details6 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
             'value': self.ol_ecva_tunnel},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group',
             'value': 'unknown'},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group',
             'value': 'unknown'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details6))

        time.sleep(10)
        self.resetFlows()
        time.sleep(10)
        self.sendTraffic(src=self.traffic_src1, dst=self.flow_dst_ip1, ping=False, hping=True, icmp_type=int(self.icmp_redirect))
        expected_flow_details7 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action',
             'value': self.ol_ecvb_tunnel},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
             'value': 'None'},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group',
             'value': self.sg_name4.lower()+"_redirect"},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group',
             'value': 'unknown'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details7))

        expected_flow_details8 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
             'value': self.ol_ecva_tunnel},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group',
             'value': 'unknown'},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group',
             'value': 'unknown'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details8))
