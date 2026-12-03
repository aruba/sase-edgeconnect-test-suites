import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom7350_58719,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom7350_58719(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    vxoa-3111:Interoperability -- <redacted-ip>_58719 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0254') + '_58719')
    
    def test_InteropUpgradeToSpecificVersionFrom7350_58719(self):
        self.systemVxoaUpgradeInteropCliTemp()
