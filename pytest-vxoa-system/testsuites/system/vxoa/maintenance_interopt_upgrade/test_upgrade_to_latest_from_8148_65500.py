import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8148_65500,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom8148_65500(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41092:Upgrade from previous version to current version -- <redacted-ip>_65500 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0302') + '_65500')

    def test_UpgradeToLatestFrom8148_65500(self):
        self.systemVxoaUpgradeOnlyCliTemp()