import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import lab_credentials

pytestmark = [
    pytest.mark.systemtest_ids_ips,
    pytest.mark.test_remote_logging_of_ips_events_non_default_facility,
    pytest.mark.skip()
]
class TestRemoteLoggingOfIpsEventsNonDefaultFacility(SystemVxoaIDSIPSTemp, TestCase):
    """
    Verify remote logging of ips events with non default facility
    VXOA-XXXXX
    author: lab_user
    Steps:
      1. Start rsyslog service on local tg
      2. Configure on SP1, the log facility "local4" for IDS/IPS events (local3 is default for IDS/IPS events)
      3. Configure on SP1, remote log receiver for the log facility configured for IDS/IPS events
      4. Set IDS/IPS mode to "IPS Lookaside"
      5. Note number of lines with expected pattern on remote log receiver
      6. Send traffic of interest
      7. Check now the number of lines with expected pattern on remote log receiver and make sure
         that there is increment.
      8. As part of cleanup, (i) remove remote log receiver from SP1, (ii) restore default log facility for
         IDS/IPS events and (iii) reset default signature profile
    """

    def init(self):
        self.tfc = "http"
        self.port = '80'
        self.dest_ip = ''
        #self.content = self.drive_data['action_inspect_http'][0]
        self.profile_name = "Default"

    def config_ips(self):
        """
        #enable IPS
        #Add security policy to inspect
        :return:
        """
        self.apply_ids_ips(mode='ips_lookaside')
        self.verify_ids_ips_state(mode='ips_lookaside')
        #self.enable_e2e_zbf()  # move this to setup also enable VRF
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="Default", dst_segment="Default",
                                   action="inspect")
        #self.create_signature_profile(self.profile_name)
        self.apply_signature_profile_to_appliance(self.ids_sps_name, self.profile_name)
        self.verify_appliance_signature_profile(self.ids_sps_name, self.profile_name)  #ecva and ecvc

    def verfiy_trfc(self, mode="allow"):
        no_of_matches = self.check_suricata_log_lines(expected_pattern=self.pattern)
        no_of_events = self.get_events(self.sp1['name'])
        #send tfc
        self.dest_ip = self.generate_network_attacks(trfc_via=self.tfc, keyword=self.content, tg_sess=self.src_sess1)
        time.sleep(30)
        # With IPS, this flow will get dropped, and because appliance doesn't receive RESET, it may
        # be in active flow state, so execute active-flows reset-all to make it ended flow
        self.spsessions[0].execute('active-flows reset-all')
        # verify suricata log file
        no_of_matches_after_tfc = self.check_suricata_log_lines(expected_pattern=self.pattern)
        # verify events
        no_of_events_after_trfc = self.get_events(self.sp1['name'])
        assert_true(int(no_of_matches_after_tfc) > int(
            no_of_matches), "Alert lines found after scan %s and Alert lines found before %s" % (
        no_of_matches_after_tfc, no_of_matches))
        assert_true(int(no_of_events_after_trfc) > int(
            no_of_events), "Events found after scan %s and events found before %s" % (
            no_of_events_after_trfc, no_of_events))
        #verify flow
        #self.dest_ip = self.get_ip(tg_sess=self.src_sess1, domain_name="www.google.com")

        if mode == "allow":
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
        elif mode == "drop":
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
                }
            ]
        self.flow_index = -1
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.dest_ip, sp=self.sp1, port=self.port, ended_flow=True, end_time='5m',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

    def start_rsyslog(self, remote_server, remote_server_ip, remote_server_sess):
        self.step.genStep("Copy rsyslog.conf file from testscript directory to /etc/ of %s" % remote_server)
        tg_root_password = lab_credentials.get('root_password')
        local_file_path = os.path.dirname(sys.modules[self.__class__.__module__].__file__)
        fl = "rsyslog.conf"
        remote_file_path = "/etc/"
        cmd = "sshpass -p %s scp -o StrictHostKeyChecking=no %s/%s root@%s:%s" % (tg_root_password, local_file_path, fl, remote_server_ip, remote_file_path)
        os.system(cmd)
        self.step.genStep("Start rsyslog service on %s" % remote_server)
        remote_server_sess.execute("service rsyslog restart")
        output = remote_server_sess.execute("service rsyslog status")
        if "Active: active (running)" in output:
            self.step.genInfo("Successfully started rsyslog service on %s" % remote_server)
        else:
            assert_true(False, "Failed to start rsyslog service on %s" % remote_server)
        # rsyslog server should be listening on UDP port 514
        self.step.genInfo("Verify rsyslog server listening on UDP port 514")
        remote_server_sess.execute("netstat -an | grep 514")

    def config_log_facility(self):
        self.step.genStep("Configure log facility for IDS/IPS events")
        logging_config = applianceGetBySp(RestURL.LOGGING_CONFIG, self.sp1)
        self.log_facility = 'local4'
        logging_config['ids'] = self.log_facility
        appliancePostBySp(RestURL.LOGGING_CONFIG, logging_config, self.sp1)
        self.step.genInfo("Successfully configured log facility for IDS/IPS events")

    def restore_log_facility(self):
        self.step.genStep("Restore log facility to local3 for IDS/IPS events")
        logging_config = applianceGetBySp(RestURL.LOGGING_CONFIG, self.sp1)
        self.log_facility = 'local3'
        logging_config['ids'] = self.log_facility
        appliancePostBySp(RestURL.LOGGING_CONFIG, logging_config, self.sp1)
        self.step.genInfo("Successfully restored log facility to local3 for IDS/IPS events")

    def config_remote_log_receiver(self):
        self.step.genStep("Configure remote log receiver for the log facility configured for IDS/IPS events")
        self.remote_logging = [{
            "ip": self.flow_src_ip1,
            "self": {
              "fac": self.log_facility,
              "min_severity": self.drive_data['logging_severity_level'][7], # Info
              "port": self.drive_data['default_port'][0],
              "protocol": self.drive_data['protocol'][0],
              "sslCert": None,
              "verifyServerCertificate": False
            }
          }]
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, self.sp1)
        self.step.genInfo("Successfully configured remote log receiver for the log facility configured for IDS/IPS events")

    def remove_remote_log_receiver(self):
        self.step.genStep("Remove remote log receiver configuration")
        self.remote_logging = []
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, self.sp1)
        self.step.genInfo("Successfully removed remote log receiver")

    def check_ids_ips_events_on_remote_log_receiver(self, log_receiver_session=None, log_receiver=None, expected_pattern=None):
        self.step.genStep("Verifying number of lines with pattern %s on remote log receiver %s" % (expected_pattern, log_receiver))
        cmd = "grep '" + expected_pattern + "' /var/log/messages | wc -l"
        # Added Control-C and statements multiple times because when ips drops flow, curl command is stuck
        # count may receive some garbage/unwanted output in it, in first attempt
        log_receiver_session.execute("\x03")
        time.sleep(5)
        count = log_receiver_session.execute(cmd)
        count = log_receiver_session.execute(cmd)
        count = log_receiver_session.execute(cmd)
        self.step.genInfo("%s number of lines present with pattern %s on remote log receiver" % (count, expected_pattern))
        return int(count)

    def test_remote_logging_of_ips_events_non_default_facility(self):
        self.start_rsyslog(remote_server=self.tgs[0]['name'], remote_server_ip=self.tgs[0]['mgmt_addr'],
                           remote_server_sess=self.tgs[0]['tgsess'])
        self.config_log_facility()
        self.config_remote_log_receiver()
        self.config_ips()
        #self.pattern, self.rule_id = self.get_events_log_msg_rule_id(self.content, self.sp1['name'])
        #self.content, self.pattern, self.rule_id = self.get_rule_keyword(self.tfc, "alert", self.sp1['name'],
        self.content, self.pattern, self.rule_id = self.get_rule_keyword(self.tfc, "drop", self.sp1['name'],
                                                                         self.profile_name)
        self.edit_signature_profile(self.profile_name, self.rule_id, "allow")
        self.verify_signature_profile_edited_rule_id(self.rule_id, "allow", self.sp1['name'])
        no_of_matches_before_tfc = self.check_ids_ips_events_on_remote_log_receiver(log_receiver_session=self.tgs[0]['tgsess'], log_receiver=self.tgs[0]['name'], expected_pattern=self.pattern)
        self.verfiy_trfc(mode="allow")
        no_of_matches_after_tfc = self.check_ids_ips_events_on_remote_log_receiver(log_receiver_session=self.tgs[0]['tgsess'], log_receiver=self.tgs[0]['name'], expected_pattern=self.pattern)
        assert_true(no_of_matches_after_tfc > no_of_matches_before_tfc, "IDS/IPS events not logged in remote log receiver")

        self.edit_signature_profile(self.profile_name, self.rule_id, "drop")
        self.verify_signature_profile_edited_rule_id(self.rule_id, "drop", self.sp1['name'])
        no_of_matches_before_tfc = no_of_matches_after_tfc
        self.verfiy_trfc(mode="drop")
        no_of_matches_after_tfc = self.check_ids_ips_events_on_remote_log_receiver(log_receiver_session=self.tgs[0]['tgsess'], log_receiver=self.tgs[0]['name'], expected_pattern=self.pattern)
        assert_true(no_of_matches_after_tfc > no_of_matches_before_tfc, "IDS/IPS events not logged in remote log receiver")

    def clear_config(self):
        #self.delete_signature_profile(self.profile_name)
        self.remove_remote_log_receiver()
        self.restore_log_facility()
        self.set_default_signature_profile()
