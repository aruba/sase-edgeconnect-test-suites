import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vrf_acl_group,
    pytest.mark.service_group,
    pytest.mark.test_tc32_64_bit_service_group_name_length
]
class Test3264BitServiceGroupNameLength(SystemVrfAclGroupTemp, TestCase):
    """
    VXOA-61476: Testcase to verify if any limitation in service group name string length
    Author: mchavda
    Category/group: acl_group, service_group
    Feature: acl group
    Supported version: 9.1.x
    Testplan/Testcase numbers: ACL_Group_2_Testplan.xlsx/5
    Test steps:
    1. Configure service group with max name length and verify address group
    2. Configure service group name length beyond max limit and verify error message.
    """

    def test_tc32_64_bit_service_group_name_length(self):
        self.configureServiceGroup(name=self.drive_data['ag_max_len_name'][0], protocol=self.protocol_tcp, includedPorts=[self.ports[0]])
        self.verifyServiceGroup(name=self.drive_data['ag_max_len_name'][0])

        with pytest.raises(EnhancedHTTPException) as excinfo:
            self.configureServiceGroup(name=self.drive_data['ag_name_beyond_max_len'][0], protocol=self.protocol_tcp, includedPorts=[self.ports[0]])

        expected_msg = self.drive_data['err_max_grp_name'][0]
        actual_msg = str(excinfo.value)

        self.step.genInfo("expected :{}".format(expected_msg))
        self.step.genInfo("actual   :{}".format(actual_msg))
        self.step.genInfo("error message: {}".format(actual_msg))
        assert_true(expected_msg in actual_msg, "Error message does not match.")
