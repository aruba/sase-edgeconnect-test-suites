import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vrf_acl_group,
    pytest.mark.address_group,
    pytest.mark.test_tc07_acl_rule_len_not_1024_chars
]
class Test07AclRuleLenNot1024Char(SystemVrfAclGroupTemp, TestCase):
    """
    VXOA-61458: Testcase to verify ACL rule length should not be more than 1024 chars
    Author: mchavda
    Category/group: acl_group, address_group
    Feature: acl group
    Supported version: 9.1.x
    Testplan/Testcase numbers: ACL_Group_2_Testplan.xlsx/14
    Test steps:
    1. Configure acl rule length more than 1024 chars
    2. Verify error message.
    """
    def init(self):
        self.end_str = "_0123456789012"
        self.acl_data = {}
        self.src_ags = []
        self.dst_ags = []
        self.skip_errors = True

    def test_tc07_acl_rule_len_not_1024_chars(self):
        ips = []
        for j in range(1, 33):
            ips.append("10.10.1.{}".format(j))
        for i in range(1, 17):
            self.src_ags.append(self.src_add_grp + str(i) + self.end_str)
            self.dst_ags.append(self.dst_add_grp + str(i) + self.end_str)
        for i in range(16):
            self.configureAddressGroup(name=self.src_ags[i], includedIps=[ips[i]])
            self.configureAddressGroup(name=self.dst_ags[i], includedIps=[ips[i+16]])
        self.acl_data['src_addrgrp_groups'] = "|".join(self.src_ags)
        self.acl_data['dst_addrgrp_groups'] = "|".join(self.dst_ags)
        self.step.genInfo("Src address groups name :{}".format(self.src_ags))
        self.step.genInfo("Dst address groups name :{}".format(self.dst_ags))
        self.step.genInfo("Address groups IPs :{}".format(self.acl_data))
        with pytest.raises(EnhancedHTTPException) as excinfo:
            self.addAclPolicy(self.sp1, acl_name=self.acl_name, priority=self.acl_prio51, data=self.acl_data)

        expected_msg = self.drive_data['err_acl_rule_len_1024'][1]
        actual_msg = str(excinfo.value)

        self.step.genInfo("expected :{}".format(expected_msg))
        self.step.genInfo("actual   :{}".format(actual_msg))
        assert_true(expected_msg in actual_msg, "Error str msg does not match.")
