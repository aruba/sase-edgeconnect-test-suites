import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vrf_acl_group,
    pytest.mark.address_group,
    pytest.mark.test_tc03_64_bit_group_name_length
]
class Test0364BitGroupNameLength(SystemVrfAclGroupTemp, TestCase):
    """
    VXOA-61454: Testcase to verify if any limitation in group name string length
    Author: mchavda
    Category/group: acl_group, address_group
    Feature: acl group
    Supported version: 9.1.x
    Testplan/Testcase numbers: ACL_Group_2_Testplan.xlsx/13
    Test steps:
    1. Configure address group with max name length and verify address group
    2. Configure address group name length beyond max limit and verify error message.
    """

    def test_tc03_64_bit_group_name_length(self):
        self.configureAddressGroup(name=self.drive_data['ag_max_len_name'][0], includedIps=[self.drive_data['ip_format'][0]])
        self.verifyAddressGroup(name=self.drive_data['ag_max_len_name'][0])

        with pytest.raises(EnhancedHTTPException) as excinfo:
            self.configureAddressGroup(
                name=self.drive_data['ag_name_beyond_max_len'][0],
                includedIps=[self.drive_data['ip_format'][0]]
            )

        expected_msg = "Group name cannot be longer than 64 characters."
        actual_msg = str(excinfo.value)

        self.step.genInfo("expected : {}".format(expected_msg))
        self.step.genInfo("actual   : {}".format(actual_msg))
        self.step.genInfo("error message: {}".format(actual_msg))

        assert_true(expected_msg in actual_msg)
