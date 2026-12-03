import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ips_inline,
    pytest.mark.test_ips_inline_suricata_log_rotation
]
class TestIpsInlineSuricataLogRotation(SystemVxoaIDSIPSTemp, TestCase):
    """
    Verify suricata log rotation functionality with IPS Inline.
    VXOA-XXXXX
    author: lab_user
    Steps:
    1. Make sure suricata.log file size is never greater than 1100KB (usually rotation happens when file size is around 1050KB)
    2. Use force rotation "logging files rotation force"
    3. Verify compressed files:
       - verify number of .gz files - should be one more than previous count
       - verify that latest compressed file is 1.gz
    4. Verify IPS Inline functionality
    """

    def init(self):
        self.tfc = "http"
        self.port = '80'
        self.dest_ip = ''
        #self.content = self.drive_data['action_drop_http'][0]
        self.profile_name = "Default"

    def config_ips(self):
        """
        #enable IPS Inline
        #Add security policy to inspect
        :return:
        """
        self.apply_ids_ips(mode='ips_inline')
        self.verify_ids_ips_state(mode='ips_inline')
        #self.enable_e2e_zbf()  # move this to setup also enable VRF
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="Default", dst_segment="Default",
                                   action="inspect")
        self.apply_signature_profile_to_appliance(self.ids_sps_name, self.profile_name)
        self.verify_appliance_signature_profile(self.ids_sps_name, self.profile_name)  #ecva and ecvc

    def verfiy_trfc(self):
        self.flow_index = -1   # Always interested in the last flow
        #pattern, rule_id = self.get_events_log_msg_rule_id(self.content, self.sp1['name'])
        self.content, pattern, rule_id = self.get_rule_keyword(self.tfc, "drop", self.sp1['name'],
                                                                         self.profile_name)
        no_of_matches = self.check_suricata_log_lines(expected_pattern=pattern)
        no_of_events = self.get_events(self.sp1['name'])
        ips_drop_count = self.get_ips_drop_count(self.sp1['name'])
        #send tfc
        #self.dest_ip = self.get_ip(tg_sess=self.src_sess1, domain_name="www.google.com")
        self.dest_ip = self.generate_network_attacks(trfc_via=self.tfc, keyword=self.content, tg_sess=self.src_sess1)
        time.sleep(30)
        applianceShellToCli(self.spsessions[0])
        self.spsessions[0].execute('active-flows reset-all')
        # verify suricata log file
        no_of_matches_after_tfc = self.check_suricata_log_lines(expected_pattern=pattern)
        #verify events
        no_of_events_after_trfc = self.get_events(self.sp1['name'])
        ips_drop_count_after_traffic = self.get_ips_drop_count(self.sp1['name'])

        assert_true(int(no_of_matches_after_tfc) > int(
            no_of_matches), "Alert lines found after scan %s and Alert lines found before %s" % (
           no_of_matches_after_tfc, no_of_matches))
        assert_true(int(no_of_events_after_trfc) > int(
            no_of_events), "Events found after scan %s and events found before %s" % (
            no_of_events_after_trfc, no_of_events))
        assert_true((int(ips_drop_count_after_traffic) - int(
            ips_drop_count)) == 1, "IPS drops after traffic %s and before %s" % (
            ips_drop_count_after_traffic, ips_drop_count))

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
             'value': rule_id+":"+pattern
             }
            ]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.dest_ip, sp=self.sp1, port=self.port, ended_flow=True, end_time='5m',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

    def test_ips_inline_suricata_log_rotation(self):
        self.config_ips()
        applianceCliToShell(self.spsessions[0])
        fl_size = int(self.spsessions[0].execute("cat /var/log/suricata/suricata.log | wc -c"))
        assert_true(fl_size < 1100000, "/var/log/suricata/suricata.log file size is greater than 1100000 bytes")
        num_gz_files_before = int(self.spsessions[0].execute("ls -l /var/log/suricata/suricata.log.*.gz | wc -l"))
        applianceShellToCli(self.spsessions[0])
        self.spsessions[0].execute("logging files rotation force")
        applianceCliToShell(self.spsessions[0])
        compressed_fl_size = int(self.spsessions[0].execute("zcat /var/log/suricata/suricata.log.1.gz | wc -c"))
        num_gz_files_after = int(self.spsessions[0].execute("ls -l /var/log/suricata/suricata.log.*.gz | wc -l"))
        assert_true(compressed_fl_size == fl_size, "suricata.log file size before log rotation is not equal to the size "
                "of uncompressed suricata.log.1.gz after log rotation. But, confirm that no new log message is added "
                "after checking suricata.log file size and before issuing CLI 'logging files rotation force'")
        # Following check is not working when old log files are already 30 or more
        if num_gz_files_before < 30:
            assert_true(num_gz_files_after == num_gz_files_before + 1, "Number of suricata gz files after rotation is not one "
                    "more than number of suricata gz files before rotation. num_gz_files_before: %s, num_gz_files_after: %s"
                    % (num_gz_files_before, num_gz_files_after))
        self.verfiy_trfc()

    def clear_config(self):
        applianceShellToCli(self.spsessions[0])
