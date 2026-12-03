import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_ldap
]
class TestAVCAppNameLdap(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4000:Verify Built-in applications:ldap
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_ldap'][0]
        self.ports = self.drive_data['name_ldap'][2]

    def test_AVCAppNameLdap(self):
        self.systemVxoaOverlaysAVC()
