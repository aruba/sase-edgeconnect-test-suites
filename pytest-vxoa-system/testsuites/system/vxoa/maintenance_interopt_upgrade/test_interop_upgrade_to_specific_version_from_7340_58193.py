import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom7340_58193,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom7340_58193(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    vxoa-3111:Interoperability -- <redacted-ip>_58193 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0252') + '_58193')
    
    def test_InteropUpgradeToSpecificVersionFrom7340_58193(self):
        self.systemVxoaUpgradeInteropCliTemp()
