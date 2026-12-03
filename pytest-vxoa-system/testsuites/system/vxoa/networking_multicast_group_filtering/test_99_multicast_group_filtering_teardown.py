import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_multicast2_temp import SystemVxoaMulticast2Temp


pytestmark = [
    pytest.mark.test_multicast_group_filtering,
    pytest.mark.test_99_multicast_group_filtering_teardown
]
class Test99MulticastGroupFilteringTeardown(SystemVxoaMulticast2Temp, TestCase):
    """

    VXOA-61749 Testcase to remove base config of multicast group filtering testcases
    Remove base config of multicast group filtering testcases.
    author: bharath.g-m
    """

    def init(self):
        pass

    def test_99_multicast_group_filtering_teardown(self):
        self.enable_multicast(sps=self.sps, enable=False)
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        # Enable multicast debugs
        for spsession in self.spsessions:
            spsession.execute("no logging feature pim info")
            spsession.execute("no logging feature multicast info")