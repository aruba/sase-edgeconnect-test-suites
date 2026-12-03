import lab_credentials
import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ids_ips_signature_family,
    pytest.mark.test_ips_dns_trfc_verification_5x_non_default_profile
]
class TestIPSDNSTrfcVerification5xNondefaultprrofile(SystemVxoaIDSIPSSignatureFamilyTemp, TestCase):
    """
    Verify dns traffic matching drop signature in IPS mode for applied non default profile and alerts are generated in log file and events.
    Use 5x profile on 6x suricata engine.
    VXOA-XXXXX
    Steps:
    Configure ips and apply non default 5x profile to suricata 6x engine and verify the same.
    Add security policy to inspect traffic from Default zone, Default vrf to Default zone, default vrf
    Get appropriate key word, message, rule id to match alert rule
    Get counts for no.of matches from suricata log file and no.of events before running traffic.
    Run dns traffic to match specific rule.
    Get counts for no.of matches from suricata log file and no.of events after running traffic.
    Count should be incremented after running traffic.
    Verify the flow details
    Clear added profiles.
    author: ddaneswari
    """
    def init_test(self):
        self.tfc = "dns"
        self.port = '53'
        self.dest_ip = (lab_credentials.get('ip_0385'))
        #self.content = self.drive_data['action_inspect_http'][0]
        self.profile_name_5x = "customprofileipsdns5x"

    def config_ips(self):
        """
        #enable IDS or IPS
        #Add security policy to inspect
        :return:
        """
        self.apply_ids_ips(mode='ips_lookaside')
        self.verify_ids_ips_state(mode='ips_lookaside')
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="Default", dst_segment="Default",
                                   action="inspect")
        self.create_signature_profile_with_signature_family(profile=self.profile_name_5x, signature_family="5.x")
        self.apply_signature_profile_to_appliance(profile=self.profile_name_5x, sps=self.suricata_6x_sps_name)
        self.verify_appliance_signature_profile(profile=self.profile_name_5x, sps=self.suricata_6x_sps_name)

    def verfiy_trfc(self):
        self.flow_index = -1   # Always interested in the last flow
        #pattern, rule_id = self.get_events_log_msg_rule_id(self.content, self.sp1['name'])
        self.content, pattern, rule_id = self.get_rule_keyword(self.tfc, "drop", self.sp1['name'], self.profile_name_5x)
        no_of_matches = self.check_suricata_log_lines(expected_pattern=pattern)
        no_of_events = self.get_events(self.sp1['name'])
        # send tfc
        self.generate_network_attacks(trfc_via=self.tfc, keyword=self.content, tg_sess=self.src_sess1)
        time.sleep(60)
        # verify suricata log file
        no_of_matches_after_tfc = self.check_suricata_log_lines(expected_pattern=pattern)
        # verify events
        no_of_events_after_trfc = self.get_events(self.sp1['name'])
        assert_true(int(no_of_matches_after_tfc) > int(
            no_of_matches), "Alert lines found after scan %s and Alert lines found before %s" % (
                        no_of_matches_after_tfc, no_of_matches))
        assert_true(int(no_of_events_after_trfc) > int(
                no_of_events), "Events found after scan %s and events found before %s" % (
                            no_of_events_after_trfc, no_of_events))
        # verify flow
        expected_flow_details = [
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
             'value': rule_id+":"+pattern
             }
            ]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.dest_ip, sp=self.sp1, port=self.port,
                                          end_time='5m', multiple_details=True, expected_flow_details=expected_flow_details))


    def test_ips_dns_trfc_verification_5x_non_default_profile(self):
        self.config_ips()
        self.verfiy_trfc()

    def clear_config(self):
        self.apply_signature_profile_to_appliance(profile="Default_S5", sps=self.suricata_6x_sps_name)
        self.set_default_6x_engine_signature_profile()

