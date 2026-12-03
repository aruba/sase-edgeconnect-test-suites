import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.bannerstab,
    pytest.mark.test_bannerstab_edit_monuser
]
class TestBannerstabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in banners tab
    author: zzhou
    """
    def init(self):
        self.report = BannersTab()
        
    def test_BannerstabEditMonuser(self):
        self.reportEditMonUserTemp()
