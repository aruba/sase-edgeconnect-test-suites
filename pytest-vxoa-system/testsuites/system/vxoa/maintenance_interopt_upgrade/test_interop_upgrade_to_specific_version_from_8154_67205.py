import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8154_67205,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8154_67205(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-39723:Interoperability -- <redacted-ip>_67205 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0314') + '_67205')
    
    def test_InteropUpgradeToSpecificVersionFrom8154_67205(self):
        self.systemVxoaUpgradeInteropCliTemp()
