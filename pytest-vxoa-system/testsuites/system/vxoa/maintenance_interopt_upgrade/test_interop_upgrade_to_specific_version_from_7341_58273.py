import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom7341_58273,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom7341_58273(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    vxoa-3111:Interoperability -- <redacted-ip>_58273 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0253') + '_58273')
        self.image_url = "http://" + self.img_srv + "/builds/latest/%s/image-%s.zip"
    
    def test_InteropUpgradeToSpecificVersionFrom7341_58273(self):
        self.systemVxoaUpgradeInteropCliTemp()
