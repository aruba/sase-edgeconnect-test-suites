import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ids_ips,
    pytest.mark.ids_ips_jumbo_frames,
    pytest.mark.test_ids_inter_vrf_diff_zone_match_rule_jumbo_frames_icmp
]
class TestIdsInterVrfNondefaultZoneVrfMatchRuleJumboFramesICMP(SystemVxoaIDSIPSTemp, TestCase):
    """
    Verify IDS diff non-default and diff segments. run tg to tg icmp tfc with jumbo frames tmatch idsips rules.
    VXOA-XXXXX
    Category/group:Security
    Feature:IDS/IPS
    CFD: TE-1245
    Supported version: 9.4.2+
    Steps:
    Configure ids and apply default profile
    Add two segments and apply to appiances
    Apply two different zones to appliiances
    Add inter segment Dnat rule and add security policy to inspect traffic between different zones.
    Change MTU to 9000 through out the path
    Run verify normal traffic with jumbo frames between tgs
    Run traffic between tgs to match idsips rule with jumbo frames.
    Verify flows and alerts and also tunbug gv counters
    Clear configuration
    author: ddaneswari
    """

    def init(self):
        self.tfc = "icmp"
        self.port = '0'
        self.bytes = "6000"
        self.dest_ip = ''
        self.new_zones = ["Zone10", "Zone11"]
        self.interfaces = [self.sp1_intf_to_tg, self.sp2_intf_to_tg]  # sp1 and sp2 interface
        self.vrfs = self.drive_data['all_segments']
        self.profile_name = "Default"

        app_nepk = str(self.getApplianceID(self.sp1['name']))
        app_version = getGmsRestSession(GmsRestURL.APPLIANCE_SW_VERSION % (app_nepk, False))
        active_partition = list(filter(lambda x: (x["active"]), app_version))
        current_version = active_partition[0]["build_version"]
        beyond_supported_version = compareVersion(current_version, (lab_credentials.get('ip_0431')))
        assert_true(beyond_supported_version, ("Jumbo frames related test cases are supported from " + lab_credentials.get('ip_0431') + " onwards"))

    def test_ids_inter_vrf_diff_zone_match_rule_jumbo_frames_icmp(self):
        self.add_segments(self.vrfs)
        self.enableSubnetSharing_vrf(self.sps)
        self.apply_ids_ips(mode='ids')
        self.apply_signature_profile_to_appliance(profile=self.profile_name)
        self.verify_ids_ips_state(mode='ids')
        self.verify_appliance_signature_profile(profile=self.profile_name)
        self.pattern, self.rule_id = "ETPRO MALWARE Win32/Viking.GN ICMP Echo Request", "2804962"
        self.add_zones(zones=self.new_zones)
        self.update_deployment_profile_vrf(sp=self.sp1, all_update=False,only_vrf_update=True, interfaces=[self.interfaces[0]],vrfs=[self.vrfs[0]], zones=[self.new_zones[0]])
        self.update_deployment_profile_vrf(sp=self.sp2, all_update=False,only_vrf_update=True, interfaces=[self.interfaces[1]],vrfs=[self.vrfs[1]], zones=[self.new_zones[1]])
        dnat_dest_ip = ".".join(self.flow_dst_ip1.split(".")[:-1])+".0/24"
        self.addIntersegment_DNAT(src_segment=self.vrfs[0], dst_segment=self.vrfs[1], dst_ip=dnat_dest_ip)
        self.addSecurityPolicy_vrf(src_zone=self.new_zones[0], dst_zone=self.new_zones[1], src_segment=self.vrfs[0], dst_segment=self.vrfs[1],action="inspect")
        src_seg_id = self.get_segment_id(segment=self.vrfs[0])
        dst_seg_id = self.get_segment_id(segment=self.vrfs[1])
        src_seg = self.vrfs[0] + " (" + str(src_seg_id) + ")"
        dst_seg = self.vrfs[1] + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.vrfs[0], zone_name=self.new_zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.vrfs[1], zone_name=self.new_zones[1])
        src_zone = self.new_zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.new_zones[1] + " (" + str(dst_zone_id) + ")"

        self.spsession_ecv1 = spsession = self.spsession[self.sp1['name']]
        self.spsession_ecv2 = self.spsession[self.sp2['name']]
        self.modify_mtu(9000)
        self.tunnel_mtu(9000)

        tunbug_gv_res_before_tfc_pkt_count, jumbo_frames_before_tfc = self.tunbug_results(mode='ids', reset=True)

        self.step.genStep("Send normal traffic")
        icmp_pkts_count = 2
        self.send_icmp(mode='normal',src_sess=self.src_sess1, pkts= icmp_pkts_count, dest_ip=self.flow_dst_ip1, pkt_loss="no")
        self.spsessions[0].execute('active-flows reset-all')

        tunbug_gv_res_after_tfc_pkt_count, jumbo_frames_after_trfc = self.tunbug_results(mode="ids", reset=False)

        assert_equal(tunbug_gv_res_before_tfc_pkt_count+ (icmp_pkts_count*2), tunbug_gv_res_after_tfc_pkt_count)
        assert_equal(jumbo_frames_before_tfc+ (icmp_pkts_count*2), jumbo_frames_after_trfc)

        self.flow_index = -1   # Always interested in the last flow
        no_of_matches = self.check_suricata_log_lines(expected_pattern=self.pattern)
        no_of_events = self.get_events(self.sp1['name'])

        self.step.genStep("Send malicious traffic")
        icmp_pkts_count = 1
        bytes_sent = self.send_icmp(mode='malicious',src_sess=self.src_sess1, pkts= icmp_pkts_count, dest_ip=self.flow_dst_ip1, pkt_loss="no")
        self.spsessions[0].execute('active-flows reset-all')

        tunbug_gv_res_after_maliciues_tfc_pkt_count, jumbo_frames_after_malicius_trfc = self.tunbug_results(mode="ids", reset=False)

        time.sleep(30)
        # verify suricata log file
        no_of_matches_after_tfc = self.check_suricata_log_lines(expected_pattern=self.pattern)
        ecos_info = {
                "mode": "ids",
                "src-vrf": self.vrfs[0],
                "dst-vrf": self.vrfs[1],
                "src-zone": self.new_zones[0],
                "dst-zone": self.new_zones[1]
        }
        self.verify_ecos_info(self.sp1['name'], ecos_info)
        #verify events
        no_of_events_after_trfc = self.get_events(self.sp1['name'])
        assert_true(int(no_of_matches_after_tfc) == int(
            no_of_matches) +1, "Alert lines found after scan %s and Alert lines found before %s" % (
        no_of_matches_after_tfc, no_of_matches))
        assert_true(int(no_of_events_after_trfc) == int(
            no_of_events) +1, "Events found after scan %s and events found before %s" % (
            no_of_events_after_trfc, no_of_events))

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IDS Inspection',
             'value': "Enabled"
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': "Allow"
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
             'sub_section': 'Stats',
             'flow_field': 'Outbound LAN bytes',
             'value': bytes_sent
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Inbound LAN bytes',
             'value': bytes_sent
             }
            ]

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.port, sp=self.sp1, ended_flow=True, end_time='5m', multiple_details=True, expected_flow_details=expected_flow_details))
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.port, sp=self.sp1, ended_flow=True, end_time='5m', section='General',sub_section='Stats', flow_field="Outbound Ratio", value=''))
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.port, sp=self.sp1, ended_flow=True, end_time='5m', section='General',sub_section='Stats', flow_field="Inbound Ratio", value=''))

        #verify counters
        self.step.genStep("Verify tunbug gv counters after malicius traffic")
        assert_equal(tunbug_gv_res_after_tfc_pkt_count + (icmp_pkts_count*2), tunbug_gv_res_after_maliciues_tfc_pkt_count)
        assert_equal(jumbo_frames_after_trfc + (icmp_pkts_count*2), jumbo_frames_after_malicius_trfc)

    def clear_config(self):
        self.update_deployment_profile_vrf(sp=self.sp1, all_update=False,only_vrf_update=True, interfaces=[self.interfaces[0]],vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(sp=self.sp2, all_update=False,only_vrf_update=True, interfaces=[self.interfaces[1]],vrfs=["Default"], zones=["Default"])
        self.delete_segments()
        self.delete_zones(self.new_zones)
        self.step.genStep("restore MTU to 1500")
        self.modify_mtu(1500)
        for label_id in self.label_ids:
            self.tunnel_settings["settings"][label_id]['autoMtu'] = True
            self.tunnel_settings["settings"][label_id]['mtu'] = 1500
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, self.tunnel_settings)