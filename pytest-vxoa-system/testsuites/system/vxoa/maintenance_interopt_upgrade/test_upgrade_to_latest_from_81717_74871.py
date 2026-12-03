import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81717_74871
]
class TestUpgradeToLatestFrom81717_74871(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-48980: Upgrade from previous version to current version -- <redacted-ip>_74871 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0347') + '_74871')

    def test_UpgradeToLatestFrom81717_74871(self):
        self.systemVxoaUpgradeOnlyCliTemp()