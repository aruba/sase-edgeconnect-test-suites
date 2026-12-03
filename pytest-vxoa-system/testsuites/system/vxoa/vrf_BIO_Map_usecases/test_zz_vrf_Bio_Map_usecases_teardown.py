import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_BIO_MAPS,
    pytest.mark.test_zz_vrf_bis_map_usecases_teardown
]
class TestVrfBIOMapUsecasesTeardown(SystemVrfBioMapUsecasesTemp, TestCase):
    """
    VXOA-56571:
    Clear configurations done for vrf sanity use cases.
    author: Natasha
    """

    def test_zz_vrf_sanity_usecases_teardown(self):
        self.delete_segments()
        self.gmsrest.removeApplyOverlay()