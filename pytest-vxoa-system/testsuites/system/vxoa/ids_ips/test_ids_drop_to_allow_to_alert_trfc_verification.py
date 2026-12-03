import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ids_ips,
    pytest.mark.test_ids_drop_to_allow_to_alert_trfc_verification,
    pytest.mark.systemtest_ids_ips_inline_mini_reg
]
class TestIdsADropToAllowToAlertTrfcVerification(SystemVxoaIDSIPSTemp, TestCase):
    """
    Change few signatures from drop to allow in IDS-only mode for applied and verify with traffic that alerts are not generated and flow is not dropped.
    Change few signatures from allow to alert in IDS-only mode for applied and verify with traffic that alerts are generated and flow is not dropped.
    Steps:
    Configure ids and apply non default profile.
    Add security policy to inspect traffic from Default zone, Default vrf to Default zone, default vrf
    Get appropriate key word, message, rule id to match drop rule
    Change the rule action to allow and repeat the test, events count should not be incremented in case of allow
    Get counts for no.of matches from suricata log file and no.of events before running traffic.
    Run http traffic to match specific rule.
    Get counts for no.of matches from suricata log file and no.of events after running traffic.
    Count should not be incremented after running traffic.
    Verify the flow details
    Change the rule action to inspect(alert) and repeat the test, events count should be incremented in case of alert
    Clear added profiles.
    VXOA-XXXXX
    author: ddaneswari
    """

    def init(self):
        self.tfc = "http"
        self.port = '80'
        self.dest_ip = ''
        #self.content = self.drive_data['action_drop_http'][2]
        self.profile_name = "custprofile11"

    def config_ids(self):
        """
        #enable IDS or IPS
        #Add security policy to inspect
        :return:
        """
        self.apply_ids_ips(mode='ids')
        self.verify_ids_ips_state(mode='ids')
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="Default", dst_segment="Default",
                                   action="inspect")
        self.create_signature_profile(self.profile_name)
        self.apply_signature_profile_to_appliance(self.ids_sps_name, self.profile_name)
        self.verify_appliance_signature_profile(self.ids_sps_name, self.profile_name)  #ecva and ecvc

        #self.pattern, self.rule_id = self.get_events_log_msg_rule_id(self.content, self.sp1['name'])
        self.content, self.pattern, self.rule_id = self.get_rule_keyword(self.tfc, "drop", self.sp1['name'], self.profile_name)

    def verfiy_trfc(self, mode="allow"):
        self.flow_index = -1   # Always interested in the last flow
        no_of_matches = self.check_suricata_log_lines(expected_pattern=self.pattern)
        no_of_events = self.get_events(self.sp1['name'])
        #send tfc
        self.dest_ip = self.generate_network_attacks(trfc_via=self.tfc, keyword=self.content, tg_sess=self.src_sess1)
        #self.dest_ip = self.get_ip(tg_sess=self.src_sess1, domain_name="www.google.com")
        time.sleep(30)
        # verify suricata log file
        no_of_matches_after_tfc = self.check_suricata_log_lines(expected_pattern=self.pattern)
        # verify events
        no_of_events_after_trfc = self.get_events(self.sp1['name'])
        if mode == "allow":
            assert_equal(int(no_of_matches_after_tfc), int(
                no_of_matches), "Alert lines found after scan %s and Alert lines found before %s" % (
                            no_of_matches_after_tfc, no_of_matches))
            assert_equal(int(no_of_events_after_trfc), int(
                no_of_events), "Events found after scan %s and events found before %s" % (
                            no_of_events_after_trfc, no_of_events))
        elif mode == "inspect":
            assert_true(int(no_of_matches_after_tfc) > int(
                no_of_matches), "Alert lines found after scan %s and Alert lines found before %s" % (
                no_of_matches_after_tfc, no_of_matches))
            assert_true(int(no_of_events_after_trfc) > int(
                no_of_events), "Events found after scan %s and events found before %s" % (
                no_of_events_after_trfc, no_of_events))
        #verify flow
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
             }
            ]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.dest_ip, sp=self.sp1, port=self.port, ended_flow=True, end_time='5m',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

    def test_ids_drop_to_allow_to_alert_trfc_verification(self):
        self.config_ids()
        self.edit_signature_profile(self.profile_name, self.rule_id, "allow")
        if not compareGMSVersion('9.4.1'):
            self.verify_signature_profile_edited_rule_id(self.rule_id, "allow", self.sp1['name'])
        self.verfiy_trfc("allow")
        self.edit_signature_profile(self.profile_name, self.rule_id, "inspect")
        if not compareGMSVersion('9.4.1'):
            self.verify_signature_profile_edited_rule_id(self.rule_id, "inspect", self.sp1['name'])
        self.verfiy_trfc("inspect")

    def clear_config(self):
        self.apply_signature_profile_to_appliance(self.ids_sps_name, "Default")
        self.delete_signature_profile(self.profile_name)
