import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestUpgradeToLatestFrom6045_45885,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom6045_45885(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41079:Upgrade from previous version to current version -- <redacted-ip>_45885 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0172') + '_45885')
        self.image_url = "http://" + self.img_srv + "/builds/latest/%s/image-%s.zip"
    
    def test_UpgradeToLatestFrom6045_45885(self):
        self.systemVxoaUpgradeOnlyCliTemp()