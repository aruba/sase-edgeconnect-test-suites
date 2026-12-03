import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81510_70076,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom81510_70076(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-43563: Interoperability -- <redacted-ip>_70076 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0320') + '_70076')

    def test_InteropUpgradeToSpecificVersionFrom81510_70076(self):
        self.systemVxoaUpgradeInteropCliTemp()
