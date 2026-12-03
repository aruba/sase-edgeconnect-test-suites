import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestUpgradeToLatestFrom52132_53724,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom52132_53724(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41078:Upgrade from previous version to current version -- <redacted-ip>_53724 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0166') + '_53724')
        self.image_url = "http://" + self.img_srv + "/builds/latest/%s/image-%s.zip"
    
    def test_UpgradeToLatestFrom52132_53724(self):
        self.systemVxoaUpgradeOnlyCliTemp()