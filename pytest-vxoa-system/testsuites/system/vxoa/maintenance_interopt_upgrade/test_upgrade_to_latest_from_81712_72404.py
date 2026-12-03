import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81712_72404
]
class TestUpgradeToLatestFrom81712_72404(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-45180:Upgrade from previous version to current version -- <redacted-ip>_72404 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0342') + '_72404')
        self.image_url = "http://mi3/builds/releases/%s/image-%s.zip"

    def test_UpgradeToLatestFrom81712_72404(self):
        self.systemVxoaUpgradeOnlyCliTemp()