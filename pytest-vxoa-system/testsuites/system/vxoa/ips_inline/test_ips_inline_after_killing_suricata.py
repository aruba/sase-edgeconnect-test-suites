import time

import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ips_inline,
    pytest.mark.test_ips_inline_after_killing_suricata
]
class TestIpsInlineAfterKillingSuricata(SystemVxoaIDSIPSTemp, TestCase):
    """
    Suricata-Main process should get restarted automatically after it gets killed.
    VXOA-XXXXX 
    author: lab_user
    Steps:
      1. Set IDS/IPS mode to "IPS Inline"
      2. Apply "Default" signature profile to appliances
      3. Verify that IDS/IPS mode is actually set to "IPS Inline"
      4. Verify that applied signature profile is actually "Default"
      5. Add security policy entry on sp1 for src_zone="Default", dst_zone="Default" and action set to "inspect"
      6. Kill Suricata-Main process
      7. Verify IPS Inline with traffic flow that doesn't match any rule
      8. Find a rule with action "drop"
      9. Change rule action to "inspect"
     10. Verify with traffic
     11. Change rule action to "drop"
     12. Verify with traffic
     13. Disable IDS/IPS
     14. Verify with traffic
    """

    def init(self):
        self.tfc = "http"
        self.port = '80'
        self.dest_ip = ''
        #self.content = self.drive_data['action_inspect_http'][0]
        self.profile_name = "nondefault10"

    def verfiy_trfc(self, mode="allow"):
        no_of_matches = self.check_suricata_log_lines(expected_pattern=self.pattern)
        # Send tfc
        self.dest_ip = self.generate_network_attacks(trfc_via=self.tfc, keyword=self.content, tg_sess=self.src_sess1)
        time.sleep(30)
        # With IPS, this flow will get dropped, and because appliance doesn't receive RESET, it may
        # be in active flow state, so execute active-flows reset-all to make it ended flow
        applianceShellToCli(self.spsessions[0])      # Actually it should be in cli prompt now but for some reason it is not, hence this
        self.spsessions[0].execute('active-flows reset-all')
        # Verify suricata log file
        no_of_matches_after_tfc = self.check_suricata_log_lines(expected_pattern=self.pattern)
        assert_true(int(no_of_matches_after_tfc) > int(
            no_of_matches), "Alert lines found after scan %s and Alert lines found before %s" % (
        no_of_matches_after_tfc, no_of_matches))
        # Verify flow
        #self.dest_ip = self.get_ip(tg_sess=self.src_sess1, domain_name="www.google.com")
        if mode == "allow" or mode == "inspect":
            expected_flow_details = [
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'IPS Mode',
                 'value': "Strict"
                },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Action',
                 'value': "Allow"
                }
            ]
        elif mode == "drop":
            expected_flow_details = [
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'IPS Mode',
                 'value': "Strict"
                },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Action',
                 'value': "Deny - IPS Drop"
                }
            ]
        self.flow_index = -1
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.dest_ip, sp=self.sp1, port=self.port, ended_flow=True, end_time='5m',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

    def test_ips_after_killing_suricata(self):
        self.apply_ids_ips(mode='ips_inline')
        self.create_signature_profile(self.profile_name)
        self.apply_signature_profile_to_appliance(profile=self.profile_name)
        self.verify_ids_ips_state(mode='ips_inline')
        self.verify_appliance_signature_profile(profile=self.profile_name)
        self.addSecurityPolicy_GMS(self.sp1, src_zone="Default", dst_zone="Default", action="inspect")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IPS Mode',
             'value': "Strict"
             }
        ]

        self.step.genStep("Kill Suricata-Main process")
        self.kill_suricata(self.sp1['name'])
 
        data = self.get_ids_ips_rules()
        assert len(data) > 0, "No IDS rules found"

        # Always last flow is of interest
        self.flow_index = -1

        # Test with flow that doesn't match any rule
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet', https=True, http_int='eth1', url=self.url1)
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, dst_domain=self.flow_dst_ip2, port=self.ports[1], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        self.validate_http_traffic()
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details))

        # Test with flow that matches rule
        self.content, self.pattern, self.rule_id = self.get_rule_keyword(self.tfc, "drop", self.sp1['name'],
                                                                         self.profile_name)
        self.edit_signature_profile(self.profile_name, self.rule_id, "inspect")
        time.sleep(30)
        #self.verify_signature_profile_edited_rule_id(self.rule_id, "inspect", self.sp1['name'])
        stats_before = self.get_ids_ips_stats(self.spsessions[0])
        logging.info(stats_before)
        self.verfiy_trfc(mode="inspect")
        # Adding delay so that stats file are populated
        time.sleep(20)
        stats_after = self.get_ids_ips_stats(self.spsessions[0])
        logging.info(stats_after)
        assert_true(stats_after['ips.flow_drop_count'] == stats_before['ips.flow_drop_count'])
        assert_true(stats_after['flow.tcp'] > stats_before['flow.tcp'])
        assert_true(stats_after['tcp.sessions'] > stats_before['tcp.sessions'])
        assert_true(stats_after['tcp.syn'] > stats_before['tcp.syn'])
        assert_true(stats_after['tcp.synack'] > stats_before['tcp.synack'])
        assert_true(stats_after['detect.alert'] > stats_before['detect.alert'])

        # Change rule action from inspect to drop
        stats_before = stats_after
        self.edit_signature_profile(self.profile_name, self.rule_id, "drop")
        time.sleep(30)
        self.verify_signature_profile_edited_rule_id(self.rule_id, "drop", self.sp1['name'])
        self.verfiy_trfc(mode="drop")
        # Adding delay so that stats file are populated
        time.sleep(20)
        stats_after = self.get_ids_ips_stats(self.spsessions[0])
        logging.info(stats_after)
        assert_true(stats_after['ips.flow_drop_count'] > stats_before['ips.flow_drop_count'])
        assert_true(stats_after['flow.tcp'] > stats_before['flow.tcp'])
        assert_true(stats_after['tcp.sessions'] > stats_before['tcp.sessions'])
        assert_true(stats_after['tcp.syn'] > stats_before['tcp.syn'])
        assert_true(stats_after['tcp.synack'] > stats_before['tcp.synack'])
        assert_true(stats_after['detect.alert'] > stats_before['detect.alert'])

        # Disable IDS/IPS
        self.apply_ids_ips(mode='disabled')
        self.verify_ids_ips_state(mode='disabled')
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IDS Inspection',
             'value': "Disabled: (IDS Disabled)"
             }
            ]
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet', https=True, http_int='eth1', url=self.url1)
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, dst_domain=self.flow_dst_ip2, port=self.ports[1], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        self.validate_http_traffic()
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details))

    def clear_config(self):
        self.apply_signature_profile_to_appliance(self.ids_sps_name, "Default")
        self.delete_signature_profile(self.profile_name)
