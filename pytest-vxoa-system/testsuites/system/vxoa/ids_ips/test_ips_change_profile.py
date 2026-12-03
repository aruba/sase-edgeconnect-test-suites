import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ids_ips,
    pytest.mark.test_ips_change_profile
]
class TestIpsChangeProfile(SystemVxoaIDSIPSTemp, TestCase):
    """
    Change default signature profile to another in IPS-Performant mode and verify it is updated.
    VXOA-XXXXX 
    author: lab_user
    Steps:
      1. Set IDS/IPS mode to "IPS Lookaside"
      2. Verify that IDS/IPS mode is actually set to "IPS Lookaside"
      3. Apply default profile to appliances
      4. Verify appliances' signature profile
      5. Create custom profile say custom1
      6. Apply above created custom profile to appliances
      7. Verify appliances' signature profile
    """

    def init(self):
        pass

    def test_ips_change_profile(self):
        profile = "custom1"
        self.apply_ids_ips(mode='ips_lookaside')
        self.verify_ids_ips_state(mode='ips_lookaside')
        self.apply_signature_profile_to_appliance(profile="Default")
        self.verify_appliance_signature_profile(profile="Default")
        self.create_signature_profile(profile=profile)
        self.apply_signature_profile_to_appliance(profile=profile)
        self.verify_appliance_signature_profile(profile=profile)



