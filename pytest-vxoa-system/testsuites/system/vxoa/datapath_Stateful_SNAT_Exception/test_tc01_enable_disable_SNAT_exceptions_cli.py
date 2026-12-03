import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.Stateful_SNAT_exceptions,
    pytest.mark.test_tc01_enable_disable_SNAT_exceptions_cli
]
class test_tc01_enable_disable_SNAT_exceptions_cli(SystemVxoaSystemStatefulSNATexceptionTemp, TestCase):
    """
    VXOA-xxx: User can enable/disable SNAT exceptions or show the active filtername using CLI
    Author: Natasha
    Category/group: Stateful_SNAT_exceptions
    Feature: Stateful SNAT exceptions
    Supported version: 9.5.x
    Testplan/Testcase numbers: ACL_Group_2_Testplan.xlsx/1
    Test steps:
    ECV-NVirginia-1 (config) # sh system stateful-snat-exceptions
    Stateful-SNAT exception filtername:	ag247
    ECV-NVirginia-1 (config) #
    ECV-NVirginia-1 (config) # system stateful-snat-exceptions enable ag184
    ECV-NVirginia-1 (config) # wr m
    ECV-NVirginia-1 (config) #
    ECV-NVirginia-1 (config) # sh system stateful-snat-exceptions
    Stateful-SNAT exception filtername:	ag184
    ECV-NVirginia-1 (config) #
    ECV-NVirginia-1 (config) # system stateful-snat-exceptions disable
    ECV-NVirginia-1 (config) # wr m
    ECV-NVirginia-1 (config) #
    ECV-NVirginia-1 (config) # sh system stateful-snat-exceptions
    Stateful-SNAT exception filtername:
    ECV-NVirginia-1 (config) #
    """

    def before(self):
        self.gmsrest = GmsRest()
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepk = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        self.data = {"name": "TestAG",
                "type": "AG",
                "rules": [{"includedIPs": [self.tb_params['TGA-ETH1']],
                           "excludedIPs": [],
                           "includedGroups": [],
                           "comment": "Added by automation for scale testing"}]}
        self.data_UI = {"name": "TestAGUI",
                "type": "AG",
                "rules": [{"includedIPs": [self.tb_params['TGB-ETH1']],
                           "excludedIPs": [],
                           "includedGroups": [],
                           "comment": "Added by automation for scale testing"}]}

    def test_tc01_enable_disable_SNAT_exceptions_cli(self):
        self.before()
        self.step.genStep("Create Address Group TestAG and TestAGUI")
        self.configureAddressGroup(data=self.data)
        self.configureAddressGroup(data=self.data_UI)

        self.step.genStep("Remove Stateful-SNAT exceptions filter")
        ret_a2 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % self.nepk)
        ret_a2['sfw_snat_exceptions'] = ''
        post_rest = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % self.nepk, ret_a2)
        time.sleep(30)

        self.step.genStep("Verify Stateful-SNAT exceptions filter is empty in cli")
        statefulsnatexceptions_rules = self.spsession.execute('sh system stateful-snat-exceptions')
        cli_output = "Stateful-SNAT exception filtername:\t"
        assert_equal(statefulsnatexceptions_rules.split('\r\r\n')[1],cli_output)


        self.step.genStep("Set stateful-snat-exceptions filter to TestAG in cli")
        self.spsession.execute( 'system stateful-snat-exceptions enable %s' % self.data["name"])
        self.spsession.execute('wr m')
        self.step.genStep("verify stateful-snat-exceptions as  TestAG in cli")
        statefulsnatexceptions_rules = self.spsession.execute('sh system stateful-snat-exceptions')
        cli_output = "Stateful-SNAT exception filtername:\tTestAG"
        assert_equal(statefulsnatexceptions_rules.split('\r\r\n')[1],cli_output)
        self.step.genStep("verify stateful-snat-exceptions as  TestAG in UI using REST API")
        ret_a1 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % self.nepk)
        assert_equal(ret_a1['sfw_snat_exceptions'],self.data["name"])

        self.step.genStep("Set stateful-snat-exceptions with  TestAGUI in UI using REST API")
        ret_a2 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % self.nepk)
        ret_a2['sfw_snat_exceptions']= self.data_UI["name"]
        post_rest = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % self.nepk, ret_a2)
        time.sleep(10)
        self.step.genStep("verify stateful-snat-exceptions as  TestAG=UI in UI using REST API")
        ret_a3 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % self.nepk)
        assert_equal(ret_a3['sfw_snat_exceptions'],self.data_UI["name"])
        self.step.genStep("verify stateful-snat-exceptions as  TestAGUI in cli")
        statefulsnatexceptions_rules = self.spsession.execute('sh system stateful-snat-exceptions')
        cli_output = "Stateful-SNAT exception filtername:\tTestAGUI"
        assert_equal(statefulsnatexceptions_rules.split('\r\r\n')[1],cli_output)

        self.step.genStep("Disable stateful-snat-exceptions in cli")
        self.spsession.execute('system stateful-snat-exceptions disable')
        self.spsession.execute('wr m')
        self.step.genStep("Verify Stateful-SNAT exceptions filter is empty in cli")
        statefulsnatexceptions_rules = self.spsession.execute('sh system stateful-snat-exceptions')
        self.step.genStep("verify stateful-snat-exceptions is Disable in cli")
        cli_output = "Stateful-SNAT exception filtername:\t"
        assert_equal(statefulsnatexceptions_rules.split('\r\r\n')[1],cli_output)
        self.step.genStep("verify stateful-snat-exceptions is Disable in UI")
        ret_a4 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % self.nepk)
        assert_equal(ret_a4['sfw_snat_exceptions'],'')

    def tearDown(self):
        try:
            self.step.genStep("TearDown started")
            self.step.genStep("Remove Stateful-SNAT exceptions filter")
            ret_a2 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % self.nepk)
            ret_a2['sfw_snat_exceptions'] = ''
            post_rest = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % self.nepk, ret_a2)
            time.sleep(30)
            self.step.genStep("delete Address group")
            self.deleteAllAddressGroup()
            time.sleep(30)
            self.spsession.close()
            #logger.info("closing sp session done")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass