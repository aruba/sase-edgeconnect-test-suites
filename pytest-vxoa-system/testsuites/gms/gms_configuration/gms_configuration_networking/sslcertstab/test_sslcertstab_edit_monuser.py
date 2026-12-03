import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslcertstab,
    pytest.mark.test_sslcertstab_edit_monuser
]
class TestSslCertsTabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in Ssl Certs Tab
    author: zzhou
    """
    def init(self):
        self.report = SslCertsTab()

    def test_SslCertsTabEditMonuser(self):
        self.reportEditMonUserTemp()
        
