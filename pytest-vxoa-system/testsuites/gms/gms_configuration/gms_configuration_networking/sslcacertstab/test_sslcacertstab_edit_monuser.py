import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslcacertstab,
    pytest.mark.test_sslcacertstab_edit_monuser
]
class TestSslCaCertsTabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in Ssl CA Certs Tab
    author: zzhou
    """
    def init(self):
        self.report = SslCaCertsTab()

    def test_SslCaCertsTabEditMonuser(self):
        self.reportEditMonUserTemp()
        
