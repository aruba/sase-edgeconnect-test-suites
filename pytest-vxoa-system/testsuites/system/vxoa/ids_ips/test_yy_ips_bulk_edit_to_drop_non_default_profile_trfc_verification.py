import lab_credentials
import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ids_ips,
    pytest.mark.test_yy_ips_bulk_edit_to_drop_non_default_profile_trfc_verification
]
class TestYyIpsBulkEditToDropNonDefaultProfileTrfcVerification(SystemVxoaIDSIPSTemp, TestCase):
    """
    Steps:
    Bulk edit all the rules to drop/inspect/allow in non-default profile.
    verify the config is pushed to the appliance with non-default profile.
    Verify with traffic matching drop/inspect/allow signatures and alerts are generated and flow is dropped accordingly.
    Verify the same in flow table.
    VXOA-XXXXX
    author: ddaneswari
    """

    def init(self):
        self.tfc = "dns"
        self.port = '53'
        self.dest_ip = (lab_credentials.get('ip_0385'))
        #self.content = self.drive_data['action_inspect_dns'][3]
        #self.default_profile = "Default"
        self.profile_name = "testprofile"

    def config_ips(self):
        """
        #enable IDS or IPS
        #Add security policy to inspect
        :return:
        """
        self.apply_ids_ips(mode='ips_lookaside')
        self.verify_ids_ips_state(mode='ips_lookaside')
        self.create_signature_profile(self.profile_name)
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="Default", dst_segment="Default",
                                   action="inspect")
        self.apply_signature_profile_to_appliance(self.ids_sps_name, self.profile_name)
        self.verify_appliance_signature_profile(self.ids_sps_name, self.profile_name)

        #self.pattern, self.rule_id = self.get_events_log_msg_rule_id(self.content, self.sp1['name'])
        #self.content, self.pattern, self.rule_id = self.get_rule_keyword(self.tfc, "alert", self.sp1['name'],
        self.content, self.pattern, self.rule_id = self.get_rule_keyword(self.tfc, "drop", self.sp1['name'],
                                                                         self.profile_name)
        self.bulk_edit_signature_profile_verify(self.profile_name, "drop", self.sp1['name'])

    def verfiy_trfc(self):
        self.flow_index = -1   # Always interested in the last flow
        no_of_matches = self.check_suricata_log_lines(expected_pattern=self.pattern)
        no_of_events = self.get_events(self.sp1['name'])
        #send tfc
        self.generate_network_attacks(trfc_via=self.tfc, keyword=self.content, tg_sess=self.src_sess1)
        time.sleep(30)
        # Flow will be in active state for 120 sec, so execute following cmd to end it as we are checking ended flows
        self.spsessions[0].execute('active-flows reset-all')
        # verify suricata log file
        no_of_matches_after_tfc = self.check_suricata_log_lines(expected_pattern=self.pattern)
        #verify events
        no_of_events_after_trfc = self.get_events(self.sp1['name'])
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
             }
            ]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.dest_ip, sp=self.sp1, port=self.port, ended_flow=True, end_time='5m',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

    def test_yy_ips_bulk_edit_to_drop_non_default_profile_trfc_verification(self):
        self.config_ips()
        self.verfiy_trfc()

    def clear_config(self):
        self.apply_signature_profile_to_appliance(self.ids_sps_name, "Default")
        self.delete_signature_profile(self.profile_name)



