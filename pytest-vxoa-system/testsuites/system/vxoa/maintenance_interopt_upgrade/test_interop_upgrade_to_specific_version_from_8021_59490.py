import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8021_59490,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8021_59490(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    vxoa-4158:Interoperability -- <redacted-ip>_59490 to specific version
    author: jiel
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0274') + '_59490')
        self.image_url = "http://" + self.img_srv + "/builds/latest/%s/image-%s.zip"

    def test_InteropUpgradeToSpecificVersionFrom8021_59490(self):
        self.systemVxoaUpgradeInteropCliTemp()
