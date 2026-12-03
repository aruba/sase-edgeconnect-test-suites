import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ids_ips_signature_family,
    pytest.mark.test_enabled_ids_verify_4x_5x_family_profile
]
class TestIDSVerify4xAnd5xSigntureFamily(SystemVxoaIDSIPSSignatureFamilyTemp, TestCase):
    """
    IDS Verify 4x signature family profile and 5x signature family profile.
    VXOA-XXXXX
    Steps:
    Configure ids
    Add 4.x signature profile and apply to 6x suricata engine appliances.
    Add 5.x signature profile and apply to 4x suricata engine appliance.
    Verify the profiles are updated properly.
    author: ddaneswari
    """

    def init_test(self):
        self.profile_name_4x = "testprofile1"
        self.profile_name_5x = "testprofile1_S5"

    def test_enabled_ids_verify_4x_5x_family_profile(self):
        self.apply_ids_ips(mode='ids')
        self.create_signature_profile_with_signature_family(profile=self.profile_name_4x, signature_family="4.x")
        self.apply_signature_profile_to_appliance(profile=self.profile_name_4x, sps=self.suricata_4x_sps_name)
        self.create_signature_profile_with_signature_family(profile=self.profile_name_5x, signature_family="5.x")
        self.apply_signature_profile_to_appliance(profile=self.profile_name_5x, sps=self.suricata_6x_sps_name)
        self.verify_ids_ips_state(mode='ids')
        self.verify_appliance_signature_profile(profile=self.profile_name_4x, sps=self.suricata_4x_sps_name)
        self.verify_appliance_signature_profile(profile=self.profile_name_5x, sps=self.suricata_6x_sps_name)

    def clear_config(self):
        self.apply_signature_profile_to_appliance(profile="Default", sps=self.suricata_4x_sps_name)
        self.apply_signature_profile_to_appliance(profile="Default_S5", sps=self.suricata_6x_sps_name)
        self.set_default_6x_engine_signature_profile()

