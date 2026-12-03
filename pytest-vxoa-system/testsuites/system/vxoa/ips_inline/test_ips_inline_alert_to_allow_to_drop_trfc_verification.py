import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ips_inline,
    pytest.mark.test_ips_inline_alert_to_allow_to_drop_trfc_verification
]
class TestIpsInlineAlertToAllowToDropTrfcVerification(SystemVxoaIDSIPSTemp, TestCase):
    """
    Change few signatures from alert to allow in IPS Inline mode for applied profile and verify with traffic that alerts are not generated and flow is not dropped.
    Change few signatures from allow to drop in IPS Inline mode for applied profile and verify with traffic that alerts are generated in log file, flow details, events and flow is dropped.
    VXOA-XXXXX
    author: lab_user
    Steps:
      1. Set IDS/IPS mode to "IPS Inline"
      2. Verify that IDS/IPS mode is actually set to "IPS Inline"
      3. Add security policy entry on sp1 for src_zone="Default", dst_zone="Default" and action set to "inspect"
      4. Create custom signature profile
      5. Apply above created custom signature profile to appliances
      6. Verify appliances' signature profile
      7. Find rule with "drop" action
      8. Change the action of that rule from "drop" to "inspect"
      9. Verify that rule's action is changed to "inspect"
     10. Now, change the rule's action to "allow"
     11. Send https traffic to internet
     12. Verify flow details to check that flow field "IPS Mode" value is "Strict" and "Action" value is "Allow"
     13. Verify that log is added for above rule in suricata log file and also event is generated
     14. Stop internet traffic
     14. Now, change the action from "allow" to "drop"
     15. Send https internet traffic
     16. Verify flow details to check that flow field "IPS Mode" value is "Strict" and 
         flow field "Action" value is "Deny - IPS Drop" and also verify "IPS Drop Reason" flow field value
     17. Verify that log is added for above rule in suricata log file and also event is generated
     18. Stop internet traffic
     19. Change profile on appliances to "Default" and delete custom profile created above
    """

    def init(self):
        self.tfc = "http"
        self.port = '80'
        self.dest_ip = ''
        #self.content = self.drive_data['action_inspect_http'][2]
        self.profile_name = "custprofile12"

    def config_ips(self):
        """
        #enable IPS Inline
        #Add security policy to inspect
        :return:
        """
        self.apply_ids_ips(mode='ips_inline')
        self.verify_ids_ips_state(mode='ips_inline')
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="Default", dst_segment="Default",
                                   action="inspect")
        self.create_signature_profile(self.profile_name)
        self.apply_signature_profile_to_appliance(self.ids_sps_name, self.profile_name)
        self.verify_appliance_signature_profile(self.ids_sps_name, self.profile_name)  #ecva and ecvc

        #self.pattern, self.rule_id = self.get_events_log_msg_rule_id(self.content, self.sp1['name'])
        #self.content, self.pattern, self.rule_id = self.get_rule_keyword(self.tfc, "alert", self.sp1['name'],
        self.content, self.pattern, self.rule_id = self.get_rule_keyword(self.tfc, "drop", self.sp1['name'],
                                                                         self.profile_name)
        self.edit_signature_profile(self.profile_name, self.rule_id, "inspect")
        self.verify_signature_profile_edited_rule_id(self.rule_id, "inspect", self.sp1['name'])

    def verfiy_trfc(self, mode="allow"):
        self.flow_index = -1   # Always interested in the last flow
        no_of_matches = self.check_suricata_log_lines(expected_pattern=self.pattern)
        no_of_events = self.get_events(self.sp1['name'])
        #send tfc
        self.dest_ip = self.generate_network_attacks(trfc_via=self.tfc, keyword=self.content, tg_sess=self.src_sess1)
        #self.dest_ip = self.get_ip(tg_sess=self.src_sess1, domain_name="www.google.com")
        time.sleep(30)
        #applianceShellToCli(self.spsessions[0])
        self.spsessions[0].execute('active-flows reset-all')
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
            # verify flow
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
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.dest_ip, sp=self.sp1, port=self.port,
                                      ended_flow=True, end_time='5m',
                                      multiple_details=True, expected_flow_details=expected_flow_details))

        elif mode == "drop":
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
                 'flow_field': 'IPS Mode',
                 'value': "Strict"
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
                 }
                ]
            assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.dest_ip, sp=self.sp1, port=self.port, ended_flow=True, end_time='5m',
                                              multiple_details=True, expected_flow_details=expected_flow_details))

    def test_ips_inline_alert_to_allow_to_drop_trfc_verification(self):
        self.config_ips()
        self.edit_signature_profile(self.profile_name, self.rule_id, "allow")
        self.verify_signature_profile_edited_rule_id(self.rule_id, "allow", self.sp1['name'])
        self.verfiy_trfc("allow")
        self.edit_signature_profile(self.profile_name, self.rule_id, "drop")
        self.verify_signature_profile_edited_rule_id(self.rule_id, "drop", self.sp1['name'])
        self.verfiy_trfc("drop")

    def clear_config(self):
        self.apply_signature_profile_to_appliance(self.ids_sps_name, "Default")
        self.delete_signature_profile(self.profile_name)
