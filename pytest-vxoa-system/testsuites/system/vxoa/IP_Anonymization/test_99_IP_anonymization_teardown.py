import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.IP_Anonymization,
    pytest.mark.IP_Anonymization_flow_export,
    pytest.mark.IP_Anonymization_fw_ids,
    pytest.mark.test_99_IP_anonymization_teardown
]
class Test99IPAnonymizationTeardown(SystemVxoaIPAnonymizationTemp, SystemVxoaIDSIPSTemp,TestCase):
    """
    TearDown for IP Anonymization use cases.
    author: jkumar
    """
    def setUp(self):
        self.init()

    def test_99_IP_anonymization_teardown(self):
        self.removeBIO()

    def tearDown(self):
        pass




