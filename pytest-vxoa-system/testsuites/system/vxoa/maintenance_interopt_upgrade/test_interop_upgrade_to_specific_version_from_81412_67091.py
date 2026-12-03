import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81412_67091,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom81412_67091(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-31936: Interoperability -- <redacted-ip>_67091 to specific version
    author: ytan
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0306') + '_67091')
    
    def test_InteropUpgradeToSpecificVersionFrom81412_67091(self):
        self.systemVxoaUpgradeInteropCliTemp()
