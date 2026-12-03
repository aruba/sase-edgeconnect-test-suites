import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf_smooth_migration,
    pytest.mark.test_tc02_lan_to_wan_blue_zone_red_zone_disable_vrf_e2e
]
class TestTc02LanToWanBlueZoneRedZoneDisableVrfE2E(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-57484: Testcase for Blue Zone one side and Red zone other side with VRF disable and E2E disable scenario
    author: Anil Rao
    GMS-19289: E2E gets disabled via REST API though VRF is enabled, whereas UI strictly blocks user from disabling E2E
    Features: VRF, ZBF, Firewall, Security policy
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface2]   #lan1
        self.interfaces_sp2 = [self.apply_vrf_interface3]   #lan2
        self.zones = [self.blue_zone, self.red_zone]
        self.vrfs_sp1 = [self.red_segment]
        self.vrfs_sp2 = [self.blue_segment]
        self.src_segment = self.vrfs_sp1[0]
        self.dst_segment = self.vrfs_sp2[0]
        self.flag = 0

    def test_tc02_lan_to_wan_blue_zone_red_zone_disable_vrf_e2e(self):
        self.add_zones(self.zones)
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_sp1, vrfs=self.vrfs_sp1, zones=[self.zones[0]])
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces_sp2, vrfs=self.vrfs_sp2, zones=[self.zones[1]])

        self.step.genInfo("Adding DNAT rule")
        self.addIntersegment_DNAT(src_segment=self.vrfs_sp1[0], dst_segment=self.vrfs_sp2[0], dst_ip=self.dnat_dest_ip3)

        self.step.genInfo("Adding Security Policy")
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[1], src_segment=self.vrfs_sp1[0],
                                   dst_segment=self.vrfs_sp2[0], action="allow")

        self.step.genInfo("Verify that traffic flows after adding DNAT rule and Security policy")
        self.sendallTraffic(src=self.traffic_src2, dst=self.traffic_dst3, ping=True, tcp_ports=[], udp_ports=[])
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        expected_flow_details_sp1 = [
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
             }]

        expected_flow_details_sp2 = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'NATed Source IP',
             'value': self.snat_ip[2]
             },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'NAT IP',
             'value': self.snat_ip[2]
             }]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_ip=self.flow_dst_ip3, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_ip=self.flow_dst_ip3, sp=self.sp2, port=0, multiple_details=True, expected_flow_details=expected_flow_details_sp2))

        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[1])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[1] + " (" + str(dst_zone_id) + ")"
        map_name = self.zones[0] + " to " + self.zones[1] + " (" + str(src_zone_id) + "_" + str(dst_zone_id) + ")"
        expected_flow_details_sp1 = [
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

        expected_flow_details_sp2 = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Reason',
             'value': 'Allowed by peer'
             }]

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_ip=self.flow_dst_ip3, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_ip=self.flow_dst_ip3, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp2))

        self.abortTraffic()
        self.resetFlows()

        self.step.genStep("Delete Segments")
        self.delete_segments()

        self.step.genStep("Disable VRF")
        self.disable_vrf()

        self.step.genStep("Check if E2E is still enabled")
        e2e_status = getGmsRestSession(GmsRestURL.ZONES_EE_ENABLE)
        if e2e_status['enable'] == True:
            self.step.genInfo("E2E is still enabled, disable E2E")
            zone_e2e_data = {"enable": False}
            postGmsRestSession(GmsRestURL.ZONES_EE_ENABLE, zone_e2e_data)
            self.step.genInfo("Waiting for zone settings to get pushed to all appliances")
            time.sleep(60)
            self.step.genStep("Verify if E2E is disabled")
            e2e_status = getGmsRestSession(GmsRestURL.ZONES_EE_ENABLE)
            if e2e_status['enable'] == False:
                self.step.genInfo("E2E is disabled")
                self.flag = 1
        else:
            self.step.genInfo("E2E is disabled")
#            self.flag = 1 #remove this line once GMS-19289 is fixed

        assert_true(self.flag, "E2E is not getting disabled")

        self.step.genStep("Add zones to interfaces after disabling VRF in deployment page")
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1, zones=[self.zones[0]])
        self.update_deployment_profile(sp=self.sp2, all_update=False, zone_update=True, interfaces=self.interfaces_sp2,
                                       zones=[self.zones[1]])

        self.step.genStep("Verify that traffic flow follows old zone based firewall behavior")
        self.sendallTraffic(src=self.traffic_src2, dst=self.traffic_dst3, ping=True, tcp_ports=[], udp_ports=[])

        self.step.genStep("Verify that traffic gets dropped without security policy")
        assert_true(self.verifyFlowsCount(0, ports=['0'], protocol="icmp", sp=self.sp2, src_ip=self.flow_src_ip2,
                                          dst_ip=self.flow_dst_ip3))
        self.abortTraffic()
        self.resetFlows()

        self.step.genInfo("Adding Security Policy in appliance A and B")
        self.addSecurityPolicy(self.sp1, src_zone=self.zones[0], dst_zone="Default", action="allow")
        self.addSecurityPolicy(self.sp2, src_zone="Default", dst_zone=self.zones[1], action="allow")

        src_zone_id = self.get_zone_id_vrf(zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(zone_name=self.zones[1])
        def_zone_id = self.get_zone_id_vrf()

        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = "Default" + " (" + str(def_zone_id) + ")"
        map_name = self.zones[0] + " to " + "Default" + " (" + str(src_zone_id) + "_" + str(def_zone_id) + ")"
        expected_flow_details_sp1 = [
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

        src_zone = "Default" + " (" + str(def_zone_id) + ")"
        dst_zone = self.zones[1] + " (" + str(dst_zone_id) + ")"
        map_name = "Default" + " to " + self.zones[1] + " (" + str(def_zone_id) + "_" + str(dst_zone_id) + ")"
        expected_flow_details_sp2 = [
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

        self.step.genStep("Verify that traffic flows after adding security policy")
        self.sendallTraffic(src=self.traffic_src2, dst=self.traffic_dst3, ping=True, tcp_ports=[], udp_ports=[])

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_ip=self.flow_dst_ip3, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_ip=self.flow_dst_ip3, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp2))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            self.addSecurityPolicy(self.sp1, src_zone=self.zones[0], dst_zone="Default", action="deny")
            self.addSecurityPolicy(self.sp2, src_zone="Default", dst_zone=self.zones[1], action="deny")
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)