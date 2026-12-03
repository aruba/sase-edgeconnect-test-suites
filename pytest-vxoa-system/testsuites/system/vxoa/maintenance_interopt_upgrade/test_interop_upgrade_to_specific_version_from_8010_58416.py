import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8010_58416,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8010_58416(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    vxoa-3111:Interoperability -- <redacted-ip>_58416 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0272') + '_58416')
        self.image_url = "http://" + self.img_srv + "/builds/latest/%s/image-%s.zip"
    
    def test_InteropUpgradeToSpecificVersionFrom8010_58416(self):
        self.systemVxoaUpgradeInteropCliTemp()
