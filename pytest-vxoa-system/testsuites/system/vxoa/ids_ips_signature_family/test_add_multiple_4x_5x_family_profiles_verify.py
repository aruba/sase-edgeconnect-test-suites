import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ids_ips_signature_family,
    pytest.mark.test_add_multiple_4x_5x_family_profiles_verify
]
class TestIDSVerifyMultiple4x5xSigntureFamilyProfiles(SystemVxoaIDSIPSSignatureFamilyTemp, TestCase):
    """
    VXOA-XXXXX: Verify multiple 4x and 5x signature family profile
    Steps:
    Clear all custom profiles added
    Add 5 custom signature profiles for 4x and 5x signatyre family each.
    Verify Profiles added properly
    author: ddaneswari
    """
    def init_test(self):
        self.profiles_4x = [f"testcust_profile{i}" for i in range(1, 6)]
        self.profiles_5x = [f"testcust_profile{i}_S5" for i in range(1, 6)]

    def test_add_multiple_4x_5x_family_profiles_verify(self):
        self.step.genInfo("Clear all  4x and 5.x custom signature profiles")
        self.set_default_6x_engine_signature_profile()
        self.step.genInfo("Add multiple 4x signature profiles")
        for profile in self.profiles_4x:
            self.step.genInfo(f"Add 4x signature profile{profile}")
            self.create_signature_profile_with_signature_family(profile=profile, signature_family="4.x")
        self.step.genInfo("Add multiple 5x signature profiles")
        for profile in self.profiles_5x:
            self.step.genInfo(f"Add 5x signature profile{profile}")
            self.create_signature_profile_with_signature_family(profile=profile, signature_family="5.x")
        self.step.genInfo("Verify added 4x and 5x signature profiles")
        profile_data = getGmsRestSession(GmsRestURL.IDS_SIGNATURES_PROFILES)
        added_profiles = {"4.x":[], "5.x":[]}
        for i in profile_data:
            if "Default" not in i["name"]:
                added_profiles[i["signature_family"]].append(i["name"])
        self.step.genInfo(f"Added profiles {added_profiles} and configured profiles {self.profiles_4x}  and {self.profiles_5x}")
        assert_true(added_profiles["4.x"] == self.profiles_4x, "4x profiles are not added properly")
        assert_true(added_profiles["5.x"] == self.profiles_5x, "5x profiles are not added properly")

    def clear_config(self):
        self.apply_signature_profile_to_appliance(profile="Default", sps=self.suricata_4x_sps_name)
        self.apply_signature_profile_to_appliance(profile="Default_S5", sps=self.suricata_6x_sps_name)
        self.set_default_6x_engine_signature_profile()

