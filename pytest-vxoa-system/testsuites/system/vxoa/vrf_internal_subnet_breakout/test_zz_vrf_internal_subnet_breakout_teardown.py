import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_internal_subnet_breakout,
    pytest.mark.test_zz_vrf_internal_subnet_breakout_teardown
]
class TestVrfInternalSubnetBreakoutTeardown(SystemVrfInternalSubnetBreakoutTemp, TestCase):
    """
    Clear configurations done for vrf internal subnet breakout testcases.
    author: srath
    """

    def test_zz_vrf_internal_subnet_breakout_teardown(self):
        self.delete_segments()
        self.gmsrest.removeApplyOverlay()