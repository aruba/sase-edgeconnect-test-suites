import lab_credentials
import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ids_ips_signature_family,
    pytest.mark.test_ips_dns_trfc_verification_4x_non_default_profile_action_change
]
class TestIPSDNSTrfcVerification4xNondefaultprrofileActionChange(SystemVxoaIDSIPSSignatureFamilyTemp, TestCase):
    """
    Verify traffic matching drop signature in IPS mode for applied non default profile and alerts are generated in log file and events.
    Use 4x profile on 4x suricata engine and change rule action.
    Drop to alert.
    VXOA-XXXXX
    Steps:
    Configure ips and apply non default 4x profile to suricata 4x engine and verify the same.
    Add security policy to inspect traffic from Default zone, Default vrf to Default zone, default vrf
    Get appropriate key word, message, rule id to match alert rule
    Get counts for no.of matches from suricata log file and no.of events before running traffic.
    Change the rule action from drop to inspect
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
        self.profile_name_4x = "nondefault"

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
        self.create_signature_profile_with_signature_family(profile=self.profile_name_4x, signature_family="4.x")
        self.apply_signature_profile_to_appliance(profile=self.profile_name_4x, sps=self.suricata_4x_sps_name)
        self.verify_appliance_signature_profile(profile=self.profile_name_4x, sps=self.suricata_4x_sps_name)

    def verfiy_trfc(self):
        self.flow_index = -1   # Always interested in the last flow
        #pattern, rule_id = self.get_events_log_msg_rule_id(self.content, self.sp1['name'])
        self.content, pattern, rule_id = self.get_rule_keyword(self.tfc, "drop", self.suricata_4x_sps_name[0], self.profile_name_4x)
        self.edit_signature_profile(self.profile_name_4x, rule_id, "inspect", profile_4x=True)
        no_of_matches = self.check_suricata_log_lines(sp=self.suricata_4x_sps_name[0], expected_pattern=pattern)
        no_of_events = self.get_events(self.suricata_4x_sps_name[0])
        # send tfc
        self.tgs_4x = createSpecificTgInfos([self.suricata_4x_tg], 'full')[0]
        self.generate_network_attacks(trfc_via=self.tfc, keyword=self.content, tg_sess=self.tgs_4x['tgsess'])
        time.sleep(60)
        # verify suricata log file
        no_of_matches_after_tfc = self.check_suricata_log_lines(sp=self.suricata_4x_sps_name[0], expected_pattern=pattern)
        # verify events
        no_of_events_after_trfc = self.get_events(self.suricata_4x_sps_name[0])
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
             'value': "Allow"
             }
            ]
        assert_true(self.verifyFlowDetail(src_ip=self.tgs_4x['datapath_ip'], dst_ip=self.dest_ip, sp=self.sps[3], port=self.port,ended_flow=True,
                                          end_time='5m', multiple_details=True, expected_flow_details=expected_flow_details))

    def test_ips_dns_trfc_verification_4x_non_default_profile_action_change(self):
        self.config_ips()
        self.verfiy_trfc()

    def clear_config(self):
        self.apply_signature_profile_to_appliance(profile="Default", sps=self.suricata_4x_sps_name)
        self.set_default_6x_engine_signature_profile()

