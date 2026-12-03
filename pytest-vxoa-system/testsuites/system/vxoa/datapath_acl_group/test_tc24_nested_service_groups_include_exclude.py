import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vrf_acl_group,
    pytest.mark.service_group,
    pytest.mark.test_tc24_nested_service_groups_include_exclude
]
class Test24VrfNestedServiceGroupsIncludeExclude(SystemVrfAclGroupTemp, TestCase):
    """
    VXOA-61468: Testcase to verify nested service group to existing service group under "groups to include and exclude" options
    Author: mchavda
    Category/group: acl_group, service_group
    Feature: acl group
    Supported version: 9.1.x
    Testplan/Testcase numbers: ACL_Group_2_Testplan.xlsx/10
    Test steps:
    1. Configure two level of nested service group include and exclude both
    2. Verify 3rd level of nesting should return an error.
    """
    def test_tc24_nested_service_groups_include_exclude(self):
        self.configureServiceGroup(name=self.sg_name1, protocol=self.protocol_tcp, includedPorts=["100"])
        self.configureServiceGroup(name=self.sg_name2, protocol=self.protocol_tcp, includedPorts=["200"])
        self.configureServiceGroup(name=self.sg_name3, protocol=self.protocol_tcp, includedPorts=["300"])
        self.configureServiceGroup(name=self.sg_name4, protocol=self.protocol_tcp, includedPorts=["400"])
        self.configureServiceGroup(name=self.sg_name5, protocol=self.protocol_tcp, includedPorts=["500"],
                                   includedGroups=[self.sg_name4], excludedGroups=[self.sg_name1])
        self.configureServiceGroup(name=self.sg_name6, protocol=self.protocol_tcp, includedPorts=["600"],
                                   includedGroups=[self.sg_name5], excludedGroups=[self.sg_name2])
        with pytest.raises(EnhancedHTTPException) as excinfo:
            self.configureServiceGroup(name=self.sg_name4, protocol=self.protocol_tcp, includedPorts=["700"],
                                       includedGroups=[self.sg_name6], excludedGroups=[self.sg_name3])

        expected_msg = self.drive_data['err_two_level_nested'][0]
        actual_msg = str(excinfo.value)

        self.step.genInfo("expected :{}".format(expected_msg))
        self.step.genInfo("actual   :{}".format(actual_msg))
        self.step.genInfo("error message: {}".format(actual_msg))
        assert_true(expected_msg in actual_msg, "Error str msg does not match.")
