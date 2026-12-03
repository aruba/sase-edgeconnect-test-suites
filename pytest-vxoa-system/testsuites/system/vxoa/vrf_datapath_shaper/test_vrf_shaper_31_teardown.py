import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_shaper_VRF,
    pytest.mark.test_vrf_shaper_31_teardown
]
class Testvrfshaper31teardown(SystemVxoaVrfShaperTemp, TestCase):
    """
    VXOA-58523
    Clear configurations done for vrf Shaper use cases.
    author: Natasha
    """

    def test_vrf_shaper_31_teardown(self):
        self.delete_segments()
        self.gmsrest.removeApplyOverlay()
