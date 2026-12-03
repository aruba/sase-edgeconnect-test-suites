import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8148_65500,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8148_65500(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-28228:Interoperability -- <redacted-ip>_65500 to specific version
    author: xkong
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0302') + '_65500')
    
    def test_InteropUpgradeToSpecificVersionFrom8148_65500(self):
        self.systemVxoaUpgradeInteropCliTemp()
