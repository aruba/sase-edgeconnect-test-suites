import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_sanity_usecases,
    pytest.mark.systemtest_vrf_sanity_internet_flow,
    pytest.mark.test_zz_vrf_sanity_usecases_teardown
]
class TestVrfSanityUsecasesTeardown(SystemVrfSanityUsecasesTemp, TestCase):
    """
    Clear configurations done for vrf sanity use cases.
    author: srath
    """

    def test_zz_vrf_sanity_usecases_teardown(self):
        self.delete_segments()
        self.gmsrest.removeApplyOverlay()