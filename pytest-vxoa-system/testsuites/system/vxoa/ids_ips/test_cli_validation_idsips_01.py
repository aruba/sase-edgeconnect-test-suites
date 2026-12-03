import lab_credentials
import pytest
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ids_ips,
    pytest.mark.test_cli_validation_idps_01
]
class TestCliValidationIDPS01(SystemVxoaIDSIPSTemp, TestCase):
    """
    The script tests the CLI validation for different IDPS modes by applying each mode, validating the status, and ensuring all required fields are present.
    VXOA-XXXXX 
    author: Daneswari
    Steps:
        1. Check the initial IDPS status.
        2. Apply IDS mode and validate the status.
        3. Apply IPS lookaside mode and validate the status.
        4. Apply IPS inline mode and validate the status.
    """

    def init(self):
        app_nepk = str(self.getApplianceID(self.sp1['name']))
        app_version = getGmsRestSession(GmsRestURL.APPLIANCE_SW_VERSION % (app_nepk, False))
        active_partition = list(filter(lambda x: (x["active"]), app_version))
        current_version = active_partition[0]["build_version"]
        beyond_supported_version = compareVersion(current_version, (lab_credentials.get('ip_0436')))  #### <redacted-ip>+ @VXOA-80439
        assert_true(beyond_supported_version, "IDS IPS commands are supported from 9.4.4+")

    def validate_status(self, mode, status):
        """
        Validates the status of the IDPS.

        Args:
            mode (str): The expected mode of the IDPS.
            status (str): The status string to validate.
        """
        assert_true(re.search("Enabled:\s+Yes",status),"Enabled field not set to Yes")
        assert_true(re.search(f"Mode:\s+{mode}",status),f"Mode field not set to {mode}")
        assert_true(re.search("Licensed:\s+Yes",status),"Licensed field not set to Yes")
        assert_true(re.search("License type:\s+adv_sec_standard",status),"License type field not set to adv_sec_standard")
        assert_true(re.search("Status of IDPS Engine:\s+Ready",status),"Status of IDPS Engine field not set to Ready")
        assert_true(re.search("Rules failed:\s+0",status),"Rules failed field not set to 0")

    def test_cli_validation_idps_01(self):
        idps_status = self.spsessions[0].execute('show idps status')

        required_fields = ["Enabled",
                           "Mode",
                           "Licensed",
                           "License type",
                           "Start time",
                           "Status of IDPS Engine",
                           "Rules successfully loaded",
                           "Rules failed"]

        [assert_true(field in idps_status, "Field %s not found in the idps status" % field) for field in required_fields]

        self.apply_ids_ips(mode='ids')
        self.apply_signature_profile_to_appliance(profile="Default")

        idps_status_ids = self.spsessions[0].execute('show idps status')

        self.validate_status("ids", idps_status_ids)

        self.apply_ids_ips(mode='ips_lookaside')
        self.apply_signature_profile_to_appliance(profile="Default")

        idps_status_ips = self.spsessions[0].execute('show idps status')

        self.validate_status("ips_lookaside", idps_status_ips)

        self.apply_ids_ips(mode='ips_inline')
        self.apply_signature_profile_to_appliance(profile="Default")

        idps_status_ips_inline = self.spsessions[0].execute('show idps status')

        self.validate_status("ips_inline", idps_status_ips_inline)

