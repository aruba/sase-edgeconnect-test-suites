import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ids_ips,
    pytest.mark.ids_ips_jumbo_frames,
    pytest.mark.test_ips_match_rule_jumbo_frames_icmp_passthrough
]
class TestIpsMatchRuleJumboFramesICMPPassthrough(SystemVxoaIDSIPSTemp, TestCase):
    """
    Verify IPS diff non-default and diff segments. run tg to tg icmp tfc with jumbo frames to match idsips rules via passthrough.
    VXOA-XXXXX
    Category/group:Security
    Feature:IDS/IPS
    CFD: TE-1245
    Supported version: 9.4.2+
    Steps:
    Configure ips performent and apply default profile
    Add security policy to inspect.
    Change MTU to 9000 through out the path
    Add rule to traffic go via passthrough
    Run verify normal traffic between tgs
    Run traffic between tgs to match idsips rule with jumbo frames.
    Verify flows and alerts and tunbug counters
    Clear configuration
    author: ddaneswari
    """

    def init(self):
        self.tfc = "icmp"
        self.port = '0'
        self.bytes = "6000"
        self.dest_ip = ''
        self.profile_name = "Default"

        app_nepk = str(self.getApplianceID(self.sp1['name']))
        app_version = getGmsRestSession(GmsRestURL.APPLIANCE_SW_VERSION % (app_nepk, False))
        active_partition = list(filter(lambda x: (x["active"]), app_version))
        current_version = active_partition[0]["build_version"]
        beyond_supported_version = compareVersion(current_version, (lab_credentials.get('ip_0431')))
        assert_true(beyond_supported_version, ("Jumbo frames related test cases are supported from " + lab_credentials.get('ip_0431') + " onwards"))


    def test_ips_match_rule_jumbo_frames_icmp_passthrough(self):
        self.apply_ids_ips(mode='ips_lookaside')
        self.apply_signature_profile_to_appliance(profile=self.profile_name)
        self.verify_ids_ips_state(mode='ips_lookaside')
        self.verify_appliance_signature_profile(profile=self.profile_name)
        self.pattern, self.rule_id = "ETPRO MALWARE Win32/Viking.GN ICMP Echo Request", "2804962"
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="Default", dst_segment="Default",action="inspect")
        self.configurePassthroughShaped()
        self.spsession_ecv1 = spsession = self.spsession[self.sp1['name']]
        self.spsession_ecv2 = self.spsession[self.sp2['name']]
        self.modify_mtu(9000)
        self.tunnel_mtu(9000)

        tunbug_gv_res_before_tfc_pkt_count, jumbo_frames_before_tfc = self.tunbug_results(mode='ips', reset=True)

        self.flow_index = -1   # Always interested in the last flow
        no_of_matches = self.check_suricata_log_lines(expected_pattern=self.pattern)
        no_of_events = self.get_events(self.sp1['name'])

        self.step.genStep("Send normal traffic")
        icmp_pkts_count = 2
        self.send_icmp(mode='normal',src_sess=self.src_sess1, pkts= icmp_pkts_count, dest_ip=self.flow_dst_ip1, pkt_loss="no")
        self.spsessions[0].execute('active-flows reset-all')

        tunbug_gv_res_after_tfc_pkt_count, jumbo_frames_after_trfc = self.tunbug_results(mode="ips", reset=False)

        assert_equal(tunbug_gv_res_before_tfc_pkt_count+ (icmp_pkts_count*2), tunbug_gv_res_after_tfc_pkt_count)
        assert_equal(jumbo_frames_before_tfc+ (icmp_pkts_count*2), jumbo_frames_after_trfc)

        self.step.genStep("Send malicious traffic")
        icmp_pkts_count = 1
        #Here in case of ISP-P pkts might leak so will get icmp reponces, in case of IPS-Inline its strict drop
        bytes_sent = self.send_icmp(mode='malicious', src_sess=self.src_sess1, pkts=icmp_pkts_count, dest_ip=self.flow_dst_ip1, pkt_loss="no")
        self.spsessions[0].execute('active-flows reset-all')

        tunbug_gv_res_after_maliciues_tfc_pkt_count, jumbo_frames_after_malicius_trfc = self.tunbug_results(mode="ips", reset=False)

        time.sleep(30)
        # verify suricata log file
        no_of_matches_after_tfc = self.check_suricata_log_lines(expected_pattern=self.pattern)
        ecos_info = {
                "mode": "ips-performant",
                "src-vrf": "Default",
                "dst-vrf": "Default",
                "src-zone": "Default",
                "dst-zone": "Default"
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
             'sub_section': 'Route',
             'flow_field': 'Map Name',
             'value': "map1"
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Priority in Map',
             'value': "10"
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Configured Tx Action',
             'value': "pass-through"
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IPS Mode',
             'value': "Performance"
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': "Deny - IPS Drop"
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IPS Drop Reason',
             'value': self.rule_id+":"+self.pattern
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Outbound LAN bytes',
             'value': bytes_sent
             }
            ]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.port, sp=self.sp1, ended_flow=True, end_time='5m', multiple_details=True, expected_flow_details=expected_flow_details))

        #verify counters
        self.step.genStep("Verify tunbug gv counters after malicius traffic")
        assert_equal(tunbug_gv_res_after_tfc_pkt_count+ icmp_pkts_count, tunbug_gv_res_after_maliciues_tfc_pkt_count)
        assert_equal(jumbo_frames_after_trfc+icmp_pkts_count, jumbo_frames_after_malicius_trfc)

    def clear_config(self):
        self.deleteroutemap()
        self.step.genStep("restore MTU to 1500")
        self.modify_mtu(1500)
        for label_id in self.label_ids:
            self.tunnel_settings["settings"][label_id]['autoMtu'] = True
            self.tunnel_settings["settings"][label_id]['mtu'] = 1500
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, self.tunnel_settings)
