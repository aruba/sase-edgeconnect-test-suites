import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vrf_acl_group,
    pytest.mark.service_group,
    pytest.mark.test_tc21_config_serivce_group
]
class Test21ConfigureServiceGroupDefault(SystemVrfAclGroupTemp, TestCase):
    """
    VXOA-61465: Testcase to configure service group and verify icmp, tcp and udp traffic
    Author: mchavda
    Category/group: acl_group, service_group
    Feature: acl group
    Supported version: 9.1.x
    Testplan/Testcase numbers: ACL_Group_2_Testplan.xlsx/1,2,3,4
    Test steps:
    1. Configure src and dst address group,
    2. Configure src tcp, dst tcp, src udp, dst udp, icmp service group(SG1, SG2, SG3, SG4, SG5)
    3. Configure BIO2, use protocol icmp, src-dst address group and all 5 service group in Overlay ACL
    4. Verify ping traffic matches src-dst group and icmp type service group
    5. Remove BIO2 apply overlay and abort traffic
    6. Configure BIO3, use protocol tcp, src-dst address group and all 5 dst service group in Overlay ACL
    7. Verify TCP traffic matches src-dst address group and dst service group
    8. Remove BIO3 apply overlay and abort traffic
    9. Configure BIO4, use protocol UDP, src-dst address group and all 5 dst service group in Overlay ACL
    10. Verify UDP traffic matches src-dst address group and dst service group
    11. Remove BIO4 apply overlay and abort traffic
    12. Delete all configured address group and service group
    """
    def init(self):
        self.acl_data = {"src_addrgrp_groups": self.src_add_grp, "dst_addrgrp_groups": self.dst_add_grp}

    def test_tc21_config_serivce_group(self):
        self.configureAddressGroup(name=self.src_add_grp, includedIps=[self.flow_src_ip1])  # self.flow_src_ip1
        self.configureAddressGroup(name=self.dst_add_grp, includedIps=[self.flow_dst_ip1])  # self.flow_dst_ip1
        self.configureServiceGroup(name=self.sg_name1, protocol=self.protocol_tcp, includedPorts=[self.ports[0]])
        self.configureServiceGroup(name=self.sg_name2, protocol=self.protocol_tcp, includedPorts=[self.ports[1]],
                                   includedGroups=[self.sg_name1])
        self.configureServiceGroup(name=self.sg_name3, protocol=self.protocol_udp, includedPorts=[self.ports[2]])
        self.configureServiceGroup(name=self.sg_name4, protocol=self.protocol_udp, includedPorts=[self.ports[3]],
                                   includedGroups=[self.sg_name3])
        self.configureServiceGroup(name=self.sg_name5, protocol=self.protocol_icmp, icmpTypes=[self.icmp_type_range[0]])
        self.step.genInfo(self.getServiceGroup())
        # self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        # self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)

        time.sleep(120)
        BIOdetail1 = {'name': self.BIO2,
                       'wanPorts': {"primary": [self.MPLS1, self.INET1], "backup": []},
                       'boostTraffic': True,
                       'overlayFallbackOption': '1',
                       'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                          "localBreakout": {"primary": [self.INET1], "backup": []}},
                       'match': {"overlayAcl": "{\"data\":{\"Overlay_CatchIcmp\":{\"entry\":{\""+self.acl_prio51+"\":"
                                               "{\"src_addrgrp_groups\":\""+self.src_add_grp+"\","
                                               "\"dst_addrgrp_groups\":\""+self.dst_add_grp+"\","
                                               "\"src_srvcgrp_groups\":\""+self.sg_name1+"|"+self.sg_name2+"|"+self.sg_name3+"|"+self.sg_name4+"|"+self.sg_name5+"\","
                                               "\"dst_srvcgrp_groups\":\""+self.sg_name1+"|"+self.sg_name2+"|"+self.sg_name3+"|"+self.sg_name4+"|"+self.sg_name5+"\","
                                               "\"permit\":true,\"comment\":\"Added by ACL group automation\"}}}},"
                                               "\"options\":{\"merge\":true,\"delDependent\":true}}"}}

                       #'match': {"overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"src_addrgrp_groups\":\"AG1\",\"dst_addrgrp_groups\":\"AG2\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO_vrf(BIOdetail=BIOdetail1)
        self.applyBIO(BIO=self.BIO2, sps=[self.sp1, self.sp2])
        time.sleep(30)
        self.sendTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True)
        time.sleep(40)

        expected_flow_details1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.acl_prio51)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO2},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.drive_data["ol_tunnel_icmp"][1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.drive_data["ol_tunnel_icmp"][1]},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Address Group',
             'value': self.src_add_grp},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Address Group',
             'value': self.dst_add_grp},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group',
             'value': self.sg_name5.lower()},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group',
             'value': "unknown"}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details1))

        expected_flow_details2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': 'Enforce Overlay ({})'.format(self.BIO2)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO2},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.drive_data["ol_tunnel_icmp"][0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.drive_data["ol_tunnel_icmp"][0]},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Address Group',
             'value': self.dst_add_grp},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Address Group',
             'value': self.src_add_grp},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group',
             'value': self.sg_name5.lower()},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group',
             'value': "unknown"}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details2))

        BIOdetail2 = {'name': self.BIO3,
                      'wanPorts': {"primary": [self.MPLS1, self.INET1], "backup": []},
                      'boostTraffic': True,
                      'overlayFallbackOption': '1',
                      'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                         "localBreakout": {"primary": [self.INET1], "backup": []}},
                      'match': {"overlayAcl": "{\"data\":{\"Overlay_CatchTcp\":{\"entry\":{\""+self.acl_prio51+"\":"
                                              "{\"src_addrgrp_groups\":\""+self.src_add_grp+"\","
                                              "\"dst_addrgrp_groups\":\""+self.dst_add_grp+"\","
                                              "\"dst_srvcgrp_groups\":\""+self.sg_name1+"|"+self.sg_name2+"|"+self.sg_name3+"|"+self.sg_name4+"|"+self.sg_name5+"\","
                                              "\"protocol\":\"tcp\","
                                              "\"permit\":true,\"comment\":\"Added by ACL group automation\"}}}},"
                                              "\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.gmsrest.removeApplyOverlay()
        self.abortTraffic()
        self.createBIO_vrf(BIOdetail=BIOdetail2)
        self.applyBIO(BIO=self.BIO3, sps=[self.sp1, self.sp2])
        time.sleep(40)
        self.sendTraffic(src=self.traffic_src1, dst=self.traffic_dst1, tcp_ports=[self.ports[0]], ping=False, tcp=True)

        expected_flow_details3 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.acl_prio51)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'tcp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO3},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action',
             'value': self.drive_data["ol_tunnel_tcp"][1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
             'value': self.drive_data["ol_tunnel_tcp"][1]},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Address Group',
             'value': self.src_add_grp},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Address Group',
             'value': self.dst_add_grp},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group',
             'value': 'unknown'},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group',
             'value': "{},{}".format(self.sg_name1.lower(), self.sg_name2.lower())}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=self.ports[0],
                                          multiple_details=True, expected_flow_details=expected_flow_details3))

        expected_flow_details4 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': 'Enforce Overlay ({})'.format(self.BIO3)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'tcp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO3},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action',
             'value': self.drive_data["ol_tunnel_tcp"][0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
             'value': self.drive_data["ol_tunnel_tcp"][0]},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Address Group',
             'value': self.dst_add_grp},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Address Group',
             'value': self.src_add_grp},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group',
             'value': "{},{}".format(self.sg_name1.lower(), self.sg_name2.lower())},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group',
             'value': 'unknown'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=self.ports[0],
                                          multiple_details=True, expected_flow_details=expected_flow_details4))

        BIOdetail3 = {'name': self.BIO4,
                      'wanPorts': {"primary": [self.MPLS1, self.INET1], "backup": []},
                      'boostTraffic': True,
                      'overlayFallbackOption': '1',
                      'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                         "localBreakout": {"primary": [self.INET1], "backup": []}},
                      'match': {"overlayAcl": "{\"data\":{\"Overlay_CatchUdp\":{\"entry\":{\""+self.acl_prio51+"\":"
                                              "{\"src_addrgrp_groups\":\""+self.src_add_grp+"\","
                                              "\"dst_addrgrp_groups\":\""+self.dst_add_grp+"\","
                                              "\"dst_srvcgrp_groups\":\""+self.sg_name1+"|"+self.sg_name2+"|"+self.sg_name3+"|"+self.sg_name4+"|"+self.sg_name5+"\","
                                              "\"protocol\":\"udp\","
                                              "\"permit\":true,\"comment\":\"Added by ACL group automation\"}}}},"
                                              "\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.gmsrest.removeApplyOverlay()
        self.abortTraffic()
        self.createBIO_vrf(BIOdetail=BIOdetail3)
        self.applyBIO(BIO=self.BIO4, sps=[self.sp1, self.sp2])
        time.sleep(40)
        self.sendTraffic(src=self.traffic_src1, dst=self.traffic_dst1, udp_ports=[self.ports[2]], ping=False, udp=True)

        expected_flow_details5 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.acl_prio51)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'udp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO4},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action',
             'value': self.drive_data["ol_tunnel_udp"][1]},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Address Group',
             'value': self.src_add_grp},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Address Group',
             'value': self.dst_add_grp},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group',
             'value': 'unknown'},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group',
             'value': "{},{}".format(self.sg_name3.lower(), self.sg_name4.lower())}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=self.ports[2],
                                  multiple_details=True, expected_flow_details=expected_flow_details5))

        expected_flow_details6 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'udp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
             'value': self.drive_data["ol_tunnel_udp"][0]},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Address Group',
             'value': 'unknown'},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Address Group',
             'value': 'unknown'},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Src Service Group',
             'value': 'unknown'},
            {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Service Group',
             'value': 'unknown'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=self.ports[2],
                                  multiple_details=True, expected_flow_details=expected_flow_details6))
