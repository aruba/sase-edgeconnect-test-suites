import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vrf_acl_group,
    pytest.mark.service_group,
    pytest.mark.test_tc29_security_policy_with_address_service_group_with_same_blue_seg
]
class Test29SecurityPolicyWithAddressServiceGroupSameBlueSeg(SystemVrfAclGroupTemp, TestCase):
    """
    VXOA-61473: Testcase to configure security policy along with src and dst address group, service group and same blue-blue segmentation
    Author: mchavda
    Category/group: acl_group, address_group, service_group
    Feature: acl group
    Supported version: 9.1.x
    Testplan/Testcase numbers: ACL_Group_2_Testplan.xlsx/106
    Test steps:
    1. Configure red and blue VRF for lan0 and lan1 on deployment page
    2. Configure address group(src and dst) and service group SG1
    3. Create default BIO
    4. Create ACL policy(ACL1) with priority(51), protocol(tcp), src vrf(blue), dst vrf(blue) and above configured address group and service group
    5. Create security policy(Blue-Blue) with priority 1500 and acl policy ACL1
    6. Send tcp traffic between TGA1 to TGB1, Verify flow details with correct security rule being hit.
    7. Restore all configuration in Teardown
    """
    def init(self):
        self.interfaces = [self.apply_vrf_interface1, self.apply_vrf_interface2]
        self.vrfs = ["blue", "red"]
        self.zones = ["Default", "Default"]
        self.sec_policy_prio = 1500
        self.sec_policy_prio1 = 2000
        self.blue_seg_id = self.get_segment_id(self.vrfs[0])
        self.red_seg_id = self.get_segment_id(self.vrfs[1])
        self.def_seg_id = self.get_segment_id()
        self.acl_data = {"src_addrgrp_groups": self.src_add_grp, "dst_addrgrp_groups": self.dst_add_grp,
                         "src_srvcgrp_groups": self.sg_name1,
                         "dst_srvcgrp_groups": self.sg_name2, "protocol": "tcp",
                         "src_vrf": self.blue_seg_id, "dst_vrf": self.blue_seg_id}
        self.acl_data1 = {"src_addrgrp_groups": self.src_add_grp, "dst_addrgrp_groups": self.dst_add_grp1,
                          "src_srvcgrp_groups": self.sg_name1,
                          "dst_srvcgrp_groups": self.sg_name2,"protocol": "tcp",
                          "src_vrf": self.blue_seg_id, "dst_vrf": self.red_seg_id}

    def test_tc29_security_policy_with_address_service_group_with_same_blue_seg(self):
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs,
                                           zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs,
                                           zones=self.zones)
        self.configureAddressGroup(name=self.src_add_grp, includedIps=[self.flow_src_ip1])  # self.flow_dst_ip1
        self.configureAddressGroup(name=self.dst_add_grp, includedIps=[self.flow_dst_ip1])  # self.flow_dst_ip1
        self.configureAddressGroup(name=self.dst_add_grp1, includedIps=[self.flow_dst_ip2])  # self.flow_dst_ip1
        self.configureServiceGroup(name=self.sg_name1, protocol=self.protocol_tcp,
                                   includedPorts=[self.ports[0]])
        self.configureServiceGroup(name=self.sg_name2, protocol=self.protocol_tcp,
                                   includedPorts=[self.ports[1]])
        self.createBIO_vrf()
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
        time.sleep(30)
        self.addAclPolicy(self.sp1, acl_name=self.acl_name, priority=self.acl_prio51, data=self.acl_data)
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.vrfs[0],
                                   dst_segment=self.vrfs[0], acl=self.acl_name, priority=self.sec_policy_prio, action="allow")
        time.sleep(30)
        self.sendTraffic(tcp=True, ping=False, src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, src_port=self.ports[0], dst_port=self.ports[1])

        expected_flow_details1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action',
             'value': self.drive_data["ol_tunnel"][1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
             'value': self.drive_data["ol_tunnel"][1]},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Address Group',
             'value': self.src_add_grp},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Address Group',
             'value': self.dst_add_grp},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group',
             'value': "{}".format(self.sg_name1.lower())},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group',
             'value': "{}".format(self.sg_name2.lower())},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment',
             'value': "{} ({})".format(self.vrfs[0], self.blue_seg_id)},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment',
             'value': "{} ({})".format(self.vrfs[0], self.blue_seg_id)},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action',
             'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map (ACL)',
             'value': "{} (ACL: {})".format(self.sec_policy_prio, self.acl_prio51)}]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=self.ports[0],
                                  multiple_details=True, expected_flow_details=expected_flow_details1))

        expected_flow_details2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': 'Enforce Overlay ({})'.format(self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action',
             'value': self.drive_data["ol_tunnel"][0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
             'value': self.drive_data["ol_tunnel"][0]},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Address Group',
             'value': self.dst_add_grp},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Address Group',
             'value': self.src_add_grp},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group',
             'value': "{}".format(self.sg_name2.lower())},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group',
             'value': "{}".format(self.sg_name1.lower())},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment',
             'value': "{} ({})".format(self.vrfs[0], self.blue_seg_id)},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment',
             'value': "{} ({})".format(self.vrfs[0], self.blue_seg_id)},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action',
             'value': 'Allow'}]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=self.ports[0],
                                  multiple_details=True, expected_flow_details=expected_flow_details2))

    def after(self):
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=["Default", "Default"],
                                           zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=["Default", "Default"],
                                           zones=self.zones)
        self.deleteSecurityPolicy_vrf(policy='default', src_zone="Default", dst_zone="Default", src_segment=self.vrfs[0],
                                      dst_segment=self.vrfs[0])
        self.deleteAclPolicy(self.sp1, acl_name=self.acl_name)
