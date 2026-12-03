import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81412_67091,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom81412_67091(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41096:Upgrade from previous version to current version -- <redacted-ip>_67091 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0306') + '_67091')

    def test_UpgradeToLatestFrom81412_67091(self):
        self.systemVxoaUpgradeOnlyCliTemp()