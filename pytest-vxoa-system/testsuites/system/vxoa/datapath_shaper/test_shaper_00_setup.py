import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b1,
    pytest.mark.shaper_b3,
    pytest.mark.shaper_b2,
    pytest.mark.shaper_b4,
    pytest.mark.shaper_b5,
    pytest.mark.systemtest_vxoa_shaper_mini,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_setup
]
class TestShaperSetup(SystemVxoaShaperTemp, TestCase):
    """
    Setup for Shaper test cases

    author: yizhang
    """
    def init(self):
        self.sps_name = ['a', 'b', 'c']

    def test_shaper_setup(self):
        self.restoreLabels()
