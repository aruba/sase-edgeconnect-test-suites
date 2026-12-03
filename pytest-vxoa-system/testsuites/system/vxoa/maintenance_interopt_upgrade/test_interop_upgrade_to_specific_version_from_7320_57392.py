import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom7320_57392,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom7320_57392(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    vxoa-3111:Interoperability -- <redacted-ip>_57392 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0250') + '_57392')
        self.image_url = "http://" + self.img_srv + "/builds/latest/%s/image-%s.zip"
    
    def test_InteropUpgradeToSpecificVersionFrom7320_57392(self):
        self.systemVxoaUpgradeInteropCliTemp()
