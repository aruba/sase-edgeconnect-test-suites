import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_regions,
    pytest.mark.networking_multi_regions,
    pytest.mark.test_multi_regions_refresh_after_15mins_inactivity
]
class TestMultiRegionsRefreshAfter15minsInactivity(SystemVxoaMultiRegionsTemp, TestCase):
    """
    VXOA-52868: Multi-Region17: Verification of route refresh occurring after 15 minutes of inactivity

    author: yizhang
    """

    def init(self):
        # [hub, spoke]
        self.sp_names = ['c1', 'c3']
        self.max_time = 900

    def test_multi_regions_refresh_after_15mins_inactivity(self):
        self.current_time = []
        for spsession in self.spsessions:
            response = spsession.execute("show subnet debug module")
            time_since_change = int(re.findall(r'time since change.*?(\d+)', response)[0])
            self.step.genInfo("Verify 'time since change' is not more than 900 seconds.")
            assert_true(time_since_change <= self.max_time)
            self.current_time.append(time_since_change)