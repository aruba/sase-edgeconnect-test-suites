import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.Stateful_SNAT_exceptions,
    pytest.mark.test_tc15_zz_teardown
]
class test_tc15_zz_teardown(SystemVxoaSystemStatefulSNATexceptionTemp, TestCase):
    """
    VXOA-xxxx:teardown for snat stateful exception.
    author: Natasha
    """

    def test_tc15_zz_teardown(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.disable_vrf()


