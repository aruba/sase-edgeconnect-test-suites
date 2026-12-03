import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81413_67344,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom81413_67344(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-31937: Interoperability -- <redacted-ip>_67344 to specific version
    author: ytan
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0307') + '_67344')
    
    def test_InteropUpgradeToSpecificVersionFrom81413_67344(self):
        self.systemVxoaUpgradeInteropCliTemp()
