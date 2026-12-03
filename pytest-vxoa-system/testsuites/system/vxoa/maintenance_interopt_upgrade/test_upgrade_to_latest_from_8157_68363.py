import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8157_68363,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom8157_68363(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41104:Upgrade from previous version to current version -- <redacted-ip>_68363 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0317') + '_68363')

    def test_UpgradeToLatestFrom8157_68363(self):
        self.systemVxoaUpgradeOnlyCliTemp()