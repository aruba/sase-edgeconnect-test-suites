import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.confappgroup,
    pytest.mark.test_confappgroup_default_view
]
class TestConfAppGroupDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of Application Groups page
    author: jlin
    """
    def init(self):
        self.page = ConfAppGroup()
        
    def test_confappgroup_default_view(self):
        self.vxoaDefaultViewTemp()
