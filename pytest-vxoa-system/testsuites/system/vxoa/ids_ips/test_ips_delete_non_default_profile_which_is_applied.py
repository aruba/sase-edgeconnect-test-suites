import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ids_ips,
    pytest.mark.test_ips_delete_non_default_profile_which_is_applied
]
class TestIpsDeleteNonDefaultProfileWhichIsApplied(SystemVxoaIDSIPSTemp, TestCase):
    """
    IPS: Try to delete non-default profile which is applied to appliances.
    VXOA-XXXXX 
    author: lab_user
    Steps:
      1. Set IDS/IPS mode to "IPS Lookaside"
      2. Create custom signature profile and apply it to appliances
      3. Try to delete custom profile which is applied to appliances
      4. You shouldn't be allowed to delete profile which is applied to appliances.
         Please refer GMS-24154.
         Note: With releases below <redacted-ip>, it allows to delete applied non-default profile
      5. As part of cleanup, apply default profile to appliances and delete custom profile
    """

    def init(self):
        self.default_profile = "Default"
        self.profile1 = "custom1"

    def test_ips_delete_non_default_profile_which_is_applied(self):
        self.apply_ids_ips(mode='ips_lookaside')
        self.verify_ids_ips_state(mode='ips_lookaside')
        self.step.genStep("Create custom profile %s and apply it to appliances" % self.profile1)
        self.create_signature_profile(profile=self.profile1)
        self.apply_signature_profile_to_appliance(profile=self.profile1)
        self.verify_appliance_signature_profile(profile=self.profile1)
        self.step.genStep("Try to delete custom profile %s, which is applied to appliances" % self.profile1)
        self.beyond941 = compareGMSVersion('9.4.1')
        if self.beyond941:
            # JIRA ID for this change: GMS-24154
            try:
                self.delete_signature_profile(self.profile1)
            except:
                self.step.genInfo("Was not allowed to delete profile which is applied to appliances")
            else:
                assert_true(False, "Allowed to delete custom profile which is applied to appliances")
        else:
            # Note: With releases below <redacted-ip>, it allows to delete applied non-default profile
            # And it shows that appliances are now applied with Default profile.
            # But, when you try to verify the applied profile on the appliances, using RESTAPI,
            # it doesn't confirm to be "Default". Profile_state is {'Default': []}, it should have been
            # {'Default': <list_of_appliance_IDs>}
            self.delete_signature_profile(self.profile1)

    def clear_config(self):
        self.apply_signature_profile_to_appliance(profile=self.profile1)
        self.verify_appliance_signature_profile(profile=self.profile1)
        self.delete_signature_profile(self.profile1)
