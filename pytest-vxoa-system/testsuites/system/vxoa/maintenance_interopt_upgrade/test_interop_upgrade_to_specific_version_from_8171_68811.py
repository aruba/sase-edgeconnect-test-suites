import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8171_68811
]
class TestInteropUpgradeToSpecificVersionFrom8171_68811(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-41076:Interoperability -- <redacted-ip>_68811 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0331') + '_68811')
    
    def test_InteropUpgradeToSpecificVersionFrom8171_68811(self):
        self.systemVxoaUpgradeInteropCliTemp()
