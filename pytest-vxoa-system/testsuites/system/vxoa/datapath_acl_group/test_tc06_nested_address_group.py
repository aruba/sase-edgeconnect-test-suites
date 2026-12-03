import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vrf_acl_group,
    pytest.mark.address_group,
    pytest.mark.test_tc06_nested_address_group
]
class Test06NestedAddressGroup(SystemVrfAclGroupTemp, TestCase):
    """
    VXOA-61457: Testcase to verify nested address group to existing address group under "groups to include" options
    Author: mchavda
    Category/group: acl_group, address_group
    Feature: acl group
    Supported version: 9.1.x
    Testplan/Testcase numbers: ACL_Group_2_Testplan.xlsx/16
    Test steps:
    1. Configure two level of nested address group
    2. Verify 3rd level of nesting should return an error.
    """
    def test_tc06_nested_address_group(self):
        self.configureAddressGroup(name=self.ag_name1, includedIps=[self.flow_dst_ip1]) #self.flow_dst_ip1
        self.configureAddressGroup(name=self.ag_name2, includedIps=[self.flow_dst_ip2], includedGroups=[self.ag_name1]) # self.flow_dst_ip2
        self.configureAddressGroup(name=self.ag_name3, includedIps=[self.flow_dst_ip3], includedGroups=[self.ag_name2]) # self.flow_dst_ip3

        with pytest.raises(EnhancedHTTPException) as excinfo:
            self.configureAddressGroup(name=self.ag_name4, includedIps=[self.flow_dst_ip4], includedGroups=[self.ag_name3]) # self.flow_dst_ip4

        expected_msg = self.drive_data['err_two_level_nested'][0]
        actual_msg = str(excinfo.value)

        self.step.genInfo("expected :{}".format(expected_msg))
        self.step.genInfo("actual   :{}".format(actual_msg))
        self.step.genInfo("error message: {}".format(actual_msg))
        assert_true(expected_msg in actual_msg, "Error str msg does not match.")
