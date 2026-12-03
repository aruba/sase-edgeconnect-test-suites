import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vrf_acl_group,
    pytest.mark.address_group,
    pytest.mark.test_tc02_all_supported_ip_formats
]
class Test02ConfigureAllSupportedIpFormats(SystemVrfAclGroupTemp, TestCase):
    """
    VXOA-61453: Testcase to verify address group with all supported IP's formats with wildcards
    Author: mchavda
    Category/group: acl_group, address_group
    Feature: acl group
    Supported version: 9.1.x
    Testplan/Testcase numbers: ACL_Group_2_Testplan.xlsx/2,3,4,5,6,7,8,9,10,11,12
    Test steps:
    1. Configure all supported ip configuration in different address group
    2. Verify successfully configured all supported address groups
    """
    def test_tc02_all_supported_ip_formats(self):
        # ["<redacted-ip>/32"]
        self.step.genInfo("Configure address group: {} and IP format: {}".format(self.ag_name1, self.drive_data['ip_format'][0]))
        self.configureAddressGroup(name=self.ag_name1, includedIps=[self.drive_data['ip_format'][0]])
        # ["<redacted-ip>/16"]
        self.step.genInfo("Configure address group: {} and IP format: {}".format(self.ag_name2, self.drive_data['ip_format'][1]))
        self.configureAddressGroup(name=self.ag_name2, includedIps=[self.drive_data['ip_format'][1]])
        # ["<redacted-ip>/255.255.0.0"]
        self.step.genInfo("Configure address group: {} and IP format: {}".format(self.ag_name3, self.drive_data['ip_format'][2]))
        self.configureAddressGroup(name=self.ag_name3, includedIps=[self.drive_data['ip_format'][2]])
        # ["<redacted-ip>-10"]
        self.step.genInfo("Configure address group: {} and IP format: {}".format(self.ag_name4, self.drive_data['ip_format'][3]))
        self.configureAddressGroup(name=self.ag_name4, includedIps=[self.drive_data['ip_format'][3]])
        # ["10.30-40.0.0/16", "10.30-40.0.0/255.255.0.0"]
        self.step.genInfo("Configure address group: {} and IP format: {} {}".format(self.ag_name5, self.drive_data['ip_format'][4], self.drive_data['ip_format'][5]))
        self.configureAddressGroup(name=self.ag_name5, includedIps=[self.drive_data['ip_format'][4], self.drive_data['ip_format'][5]])
        # ["10.30.1.*"]
        self.step.genInfo("Configure address group: {} and IP format: {}".format(self.ag_name6, self.drive_data['ip_format'][6]))
        self.configureAddressGroup(name=self.ag_name6, includedIps=[self.drive_data['ip_format'][6]])
        # ["10.*.0.0/16", "10.*.0.0/255.255.0.0"]
        self.step.genInfo("Configure address group: {} and IP format: {}".format(self.ag_name7, self.drive_data['ip_format'][7], self.drive_data['ip_format'][8]))
        self.configureAddressGroup(name=self.ag_name7, includedIps=[self.drive_data['ip_format'][7], self.drive_data['ip_format'][8]])
        # ["<redacted-ip> 0.0.255.255"]
        self.step.genInfo("Configure address group: {} and IP format: {}".format(self.ag_name8, self.drive_data['ip_format'][9]))
        self.configureAddressGroup(name=self.ag_name8, includedIps=[self.drive_data['ip_format'][9]])
        # ["10.10-20.0.0 0.0.255.255"]
        self.step.genInfo("Configure address group: {} and IP format: {}".format(self.ag_name9, self.drive_data['ip_format'][10]))
        self.configureAddressGroup(name=self.ag_name9, includedIps=[self.drive_data['ip_format'][10]])
        # ["10.*.0.0 0.0.255.255"]
        self.step.genInfo("Configure address group: {} and IP format: {}".format(self.ag_name10, self.drive_data['ip_format'][11]))
        self.configureAddressGroup(name=self.ag_name10, includedIps=[self.drive_data['ip_format'][11]])

        self.verifyAddressGroup(name=self.ag_name1)
        self.verifyAddressGroup(name=self.ag_name2)
        self.verifyAddressGroup(name=self.ag_name3)
        self.verifyAddressGroup(name=self.ag_name4)
        self.verifyAddressGroup(name=self.ag_name5)
        self.verifyAddressGroup(name=self.ag_name6)
        self.verifyAddressGroup(name=self.ag_name7)
        self.verifyAddressGroup(name=self.ag_name8)
        self.verifyAddressGroup(name=self.ag_name9)
        self.verifyAddressGroup(name=self.ag_name10)
