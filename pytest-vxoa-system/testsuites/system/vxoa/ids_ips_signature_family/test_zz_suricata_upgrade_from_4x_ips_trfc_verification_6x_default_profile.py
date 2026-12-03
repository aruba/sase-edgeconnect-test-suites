import lab_credentials
import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import UpgradeAppliance
import New_UpgradeAppliance

pytestmark = [
    pytest.mark.systemtest_ids_ips_signature_family,
    pytest.mark.test_zz_suricata_upgrade_from_4x_ips_trfc_verification_6x_default_profile
]
class TestSuricata_upgrade_IPSTrfcVerification5xdefaultprrofile(SystemVxoaIDSIPSSignatureFamilyTemp, TestCase):
    """
    Test case and Suite teardown as well.
    VXOA-XXXXX
    Steps:
    Load Suricata version 4x and upgarde to 6x and verify the traffic flow
    Verify dns traffic matching drop signature in IPS mode for applied default profile.
    Verify alerts are generated in log file and events also.
    This is downgrade test scenario and teardown.

    author: ddaneswari
    """
    def init_test(self):
        self.tfc = "dns"
        self.port = '53'
        self.dest_ip = (lab_credentials.get('ip_0385'))
        self.profile_name_5x= "customprofileips4xto6x"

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
        self.apply_signature_profile_to_appliance(profile=self.profile_name_5x, sps=self.suricata_4x_sps_name)
        self.verify_appliance_signature_profile(profile=self.profile_name_5x, sps=self.suricata_4x_sps_name)

    def verfiy_trfc(self):
        self.flow_index = -1   # Always interested in the last flow
        self.content, pattern, rule_id = self.get_rule_keyword(self.tfc, "drop", self.suricata_4x_sps_name[0], self.profile_name_5x)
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
             'value': "Deny - IPS Drop"
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IPS Drop Reason',
             'value': rule_id+":"+pattern
             }
            ]

        assert_true(self.verifyFlowDetail(src_ip=self.tgs_4x['datapath_ip'], dst_ip=self.dest_ip, sp=self.sps[3], port=self.port,
                                          end_time='5m',multiple_details=True, expected_flow_details=expected_flow_details))

    def test_zz_suricata_upgrade_from_4x_ips_trfc_verification_6x_default_profile(self):
        self.upgrade_to_suricata_6x()
        self.assign_adv_sec_license(sps=self.suricata_4x_sps_name, license_type="adv_sec_standard")
        self.config_ips()
        self.verfiy_trfc()

    def upgrade_to_suricata_6x(self):
        app_version = self.spsessions[3].execute("show version")
        assert_true(self.suricata_4x_build in app_version, f"appliance is not installed with version {self.suricata_4x_build}")
        self.step.genStep("Install appliances to %s using upgrade script." % self.suricata_4x_build)
        self.step.genStep("Verify appliance is installed correctly.")
        app_6x_version = self.spsessions[0].execute("show version concise")
        matched_6x_app_ver = re.search("ECOS (.*)", app_6x_version).group(1)
        image_url = f"http://<redacted-ip>/builds/latest/image-{matched_6x_app_ver}.img"
        session = self.spsessions[3]
        UpgradeAppliance.upgrade_func(session, matched_6x_app_ver, image_url)
        session = ApplianceSession(self.sps[3])
        gms_ver = New_UpgradeAppliance.get_gms_version()
        vxoa_ver = New_UpgradeAppliance.check_appliance_version(session, None)
        [session.execute(x) for x in self.sps[3]['init_script'].split('\r\n')]
        New_UpgradeAppliance.wait_for_cipher_settings_after_empty_db([self.sps[3]], gms_ver, vxoa_ver)
        time.sleep(60)
        self.spsessions[3] = self.spsession[self.suricata_4x_sps_name[0]] = session = ApplianceSession(self.sps[3])
        self.step.genStep("Verify appliance is installed correctly.")
        app_version = session.execute("show version")
        assert_true(matched_6x_app_ver in app_version, f"appliance is installed with version {matched_6x_app_ver}")

    def clear_config(self):
        self.apply_signature_profile_to_appliance(profile="Default_S5", sps=self.suricata_4x_sps_name)
        self.set_default_6x_engine_signature_profile()
