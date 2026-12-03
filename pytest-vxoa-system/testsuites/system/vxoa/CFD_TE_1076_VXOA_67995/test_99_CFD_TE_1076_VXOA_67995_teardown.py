import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

from templates.vxoa.system_vxoa_TE_1076_VXOA_67995 import *


pytestmark = [
    pytest.mark.systemtest_cfd_te_1076,
    pytest.mark.test_99_CFD_TE_1076_VXOA_67995_teardown
]
class Test99CFDTE1076VXOA67995Teardown(SystemVxoaTE1076VXOA67995CFDTemp, TestCase):
    """
    VXOA-68935: TE-1076 Incorrect route peer selection (VXOA-67995)
                VXOA-67995 Incorrect route peer selection
                Teardown file for testcases automation scripts.
    author: rbaranwal
    Test steps:
        1. Remove appliance ecvb as hub.
        2. Remove and Delete applied overlays.
    Supported VXOA version: 9.1.7+
    Feature:
    Category/Group: systemtest_cfd_te_1076
    """
    def test_99_CFD_TE_1076_VXOA_67995_teardown(self):

        # Remove appliance ecvb as hub
        self.configureNetworkRoleAndSite([self.sp_hub], role=0)
        # Remove and delete all the existing overlays
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
