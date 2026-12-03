import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ips_inline,
    pytest.mark.test_ips_inline_stats
]
class TestIpsInlineStats(SystemVxoaIDSIPSTemp, TestCase):
    """
    Verfiy stats when ips inline is configured.
    VXOA-XXXXX
    author: lab_user
    Steps:
      1. Set IDS/IPS mode to "IPS Inline"
      2. Apply default signature profile to appliances
      3. Add security policy entry on sp1 for src_zone="Default", dst_zone="Default"
         src_segment="Default", dst_segment="Default" and action set to "inspect"
      4. Find rule with drop action and change the action to "inspect"
      5. Send traffic matching the above rule
      6. Verify flow details
      7. Verify stats like tcp, tcp sessions, syn, alert, etc. counters.
      8. Verify that, with IPS Inline and rule action inspect, flow_drop_count is not incremented
      9. Change the action of above rule from "inspect" to "drop"
     10. Again send traffic matching above rule
     11. Verify flow details
     12. Verify stats like tcp, tcp sessions, syn, alert, etc. counters.
     12. Now, verify that, with IPS Inline and rule action being drop, flow_drop_count is incremented
    """

    def init(self):
        self.tfc = "http"
        self.port = '80'
        self.dest_ip = ''
        #self.content = self.drive_data['action_inspect_http'][0]
        self.profile_name = "nondefault12"

    def config_ips(self):
        """
        #enable IPS
        #Add security policy to inspect
        :return:
        """
        self.apply_ids_ips(mode='ips_inline')
        self.verify_ids_ips_state(mode='ips_inline')
        #self.enable_e2e_zbf()  # move this to setup also enable VRF
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="Default", dst_segment="Default",
                                   action="inspect")
        self.create_signature_profile(self.profile_name)
        self.apply_signature_profile_to_appliance(self.ids_sps_name, self.profile_name)
        self.verify_appliance_signature_profile(self.ids_sps_name, self.profile_name)  #ecva and ecvc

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

    def test_ips_inline_stats(self):
        self.config_ips()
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

    def clear_config(self):
        self.apply_signature_profile_to_appliance(self.ids_sps_name, "Default")
        self.delete_signature_profile(self.profile_name)
