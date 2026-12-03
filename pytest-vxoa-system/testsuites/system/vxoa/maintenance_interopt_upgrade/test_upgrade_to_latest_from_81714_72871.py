import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81714_72871
]
class TestUpgradeToLatestFrom81714_72871(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-46283: Upgrade from previous version to current version -- <redacted-ip>_72871 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0344') + '_72871')

    def test_UpgradeToLatestFrom81714_72871(self):
        self.systemVxoaUpgradeOnlyCliTemp()