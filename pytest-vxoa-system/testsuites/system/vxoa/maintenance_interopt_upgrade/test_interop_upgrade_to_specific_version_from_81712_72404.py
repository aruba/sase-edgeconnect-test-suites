import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81712_72404
]
class TestInteropUpgradeToSpecificVersionFrom81712_72404(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-45181: Interoperability -- <redacted-ip>_72404 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0342') + '_72404')
        self.image_url = "http://mi3/builds/releases/%s/image-%s.zip"

    def test_InteropUpgradeToSpecificVersionFrom81712_72404(self):
        self.systemVxoaUpgradeInteropCliTemp()
