import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
#from pycentral.base import ArubaCentralBase

pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.test_vxoa_tc_02_oro_oto_login_verify_oap,
    pytest.mark.skip()
]
class testVxoaTc02OroOtoVerifyBasicArubaBgwDetails(SystemVxoaOroOtoTemp,TestCase):
    """
    Automation of ORO/OTO feature using CLI show command based verifications and validations
    author:     Pavan

    Topology:

    Testcase:
    Test steps:
                1. Verify  aruba central details on the Aruba Branch Gateway
                2. Verify  aruba central control-channel details on the Aruba Branch Gateway
                3. Verify  maximum supported routes on the Aruba Branch Gateway

    Supported VXOA version: 9.5
    Feature:                oro, oto
    Keyword:                oro, oto
    Category/Group:         oro_oto
    """
    def init(self):
        self.step.genStep("In testcase init")

    def test_vxoa_tc_02_oro_oto_login_verify_oap(self):

        groups = getCentralRestSession('/configuration/v2/groups?limit=20&offset=0')
        self.step.genInfo(" The groups are %s " %groups)


        data = {"_list": [{"vlan_name": [{"_action": "modify", "name": "test2"}]},
                   {"vlan_range": {"_action": "modify", "WORD": "800"}},
                   {"vlan_name_id": [{"_action": "modify", "name": "test2", "vlan-ids": "800"}]}]}

        result = postCentralRestSession('/configuration/object?commit=True&serial_num=CNMVJSP05H' , data)


    def tearDown(self):
        self.step.genStep("TC 2 : Testcase TearDown")





