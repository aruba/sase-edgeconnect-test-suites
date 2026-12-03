import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ids_ips,
    pytest.mark.test_ids_ips_update_signatures
]
class TestIdsIpsUpdateSignatures(SystemVxoaIDSIPSTemp, TestCase):
    """
    Update the signature and verify the functionality
    VXOA-XXXXX
    author: lab_user
    Steps:
      1. Set IDS/IPS mode to "IPS Lookaside"
      2. Display the signature version on appliances before signature update
      3. Update IDS/IPS Signatures from Portal
      4. Verify audit logs - either signature are up-to-date or they got updated
      5. Verify IPS Lookaside works after Updating Signatures
      6. As part of cleanup, if signatures are modified, set the profile to its original state.
    """

    def init(self):
        self.tfc = "http"
        self.port = '80'
        self.dest_ip = ''
        #self.content = self.drive_data['action_inspect_http'][0]
        self.profile_name = "Default"
        self.signature_modified = False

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

    def test_ids_ips_update_signatures(self):
        self.config_ips()
        sps = self.ids_sps_name
        ids_config = getGmsRestSession(GmsRestURL.IDS_CONFIG)
        logger.info("IDS/IPS config Before Update Signature: %s" % ids_config)
        for sp in sps:
            appliance_id = str(self.getApplianceID(sp))
            logger.info("********** Signature Version on %s Before Update Signatures: %s **********" % (sp, ids_config['configData']['idsVersions'][appliance_id]))

        self.step.genStep("Update IDS/IPS Signatures from Portal")
        start_time = time.time()
        resp = getGmsRestSession(GmsRestURL.IDS_IPS_UPDATE_SIGNATURES)
        time.sleep(2)
        end_time = time.time()
        logging.info("response: %s" % resp)
        audit_logs = self.get_audit_logs(start_time=start_time, end_time=end_time)
        name = "Downloading Signature"
        result = "Signature version up to date"
        time.sleep(60)   # Wait for signatures to get applied to appliances if it gets new signatures
        ids_config = getGmsRestSession(GmsRestURL.IDS_CONFIG)
        logger.info("IDS/IPS config After Update Signature: %s" % ids_config)
        for sp in sps:
            appliance_id = str(self.getApplianceID(sp))
            logger.info("********** Signature Version on %s After Update Signatures: %s **********" % (sp, ids_config['configData']['idsVersions'][appliance_id]))
        if self.find_in_audit_logs(audit_logs=audit_logs, name=name, result=result):
            self.step.genInfo("Expected audit log found and signature version is up to date")
        elif self.find_in_audit_logs(audit_logs=audit_logs, name=name):
            self.step.genInfo("Expected audit log found and signature is updated")
            # Verify IPS works after Updating Signatures
            #self.pattern, self.rule_id = self.get_events_log_msg_rule_id(self.content, self.sp1['name'])
            #self.content, self.pattern, self.rule_id = self.get_rule_keyword(self.tfc, "drop", self.sp1['name'],
            self.content, self.pattern, self.rule_id = self.get_rule_keyword(self.tfc, "alert", self.sp1['name'],
                                                                             self.profile_name)
            self.edit_signature_profile(self.profile_name, self.rule_id, "drop")
            self.signature_modified = True
            self.verify_signature_profile_edited_rule_id(self.rule_id, "drop", self.sp1['name'])
            self.verfiy_trfc(mode="drop")
        else:
            assert_true(False, "Expected audit log not found")

    def clear_config(self):
        if self.signature_modified:
            #self.delete_signature_profile(self.profile_name)
            self.set_default_signature_profile()
