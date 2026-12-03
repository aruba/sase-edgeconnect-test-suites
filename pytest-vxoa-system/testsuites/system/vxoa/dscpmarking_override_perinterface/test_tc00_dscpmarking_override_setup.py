import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc00_dscpmarking_override_setup
]
class TestTC00DSCPMarkingOverrideSetup(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-xxxxx: Setup to execute before executing dscp marking override testcases.
    author: rbaranwal
    """

    def test_tc00_dscpmarking_override_setup(self):
        self.update_deployment_profile(sp=self.sp1, label_update=True, interfaces=self.dep_interfaces,
                                       labels=self.dep_labels)
        self.update_deployment_profile(sp=self.sp2, label_update=True, interfaces=self.dep_interfaces,
                                       labels=self.dep_labels)