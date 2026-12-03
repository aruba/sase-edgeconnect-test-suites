import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_multicast2_temp import SystemVxoaMulticast2Temp


pytestmark = [
    pytest.mark.systemtest_multicast2,
    pytest.mark.test_99_multicast2_teardown
]
class Test99Multicast2Teardown(SystemVxoaMulticast2Temp, TestCase):
    """
    Remove base config of phase2 multicast testcases.
    VXOA-62072 Teardown for multicast phase2 (Multicast over SDWAN) testcases
    author: lab_user
    """

    def init(self):
        pass

    def test_99_multicast2_teardown(self):
        self.enable_multicast(sps=self.sps, enable=False)
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        # Enable multicast debugs
        for spsession in self.spsessions:
            spsession.execute("logging local info")
            spsession.execute("logging feature pim debug")
            spsession.execute("logging feature multicast debug")
