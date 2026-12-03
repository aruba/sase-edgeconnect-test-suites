import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_application_user_defined_saas_application,
    pytest.mark.test_app_verification_userdefined_saas_application_configuration
]
class TestAppVerificationUserdefinedSaasApplicationConfiguration(SystemVxoaUserdefinedSaasApplicationTemp,TestCase):
    """
    Verification of user defined saas application configuration and monitoring on the appliances
    1.On the saas optimization page,check the option of enable saas optimization
    2.Enable the user defined saas app for optimization and save the changes
    3.verify that when the saas app is disabled from optimize the monitoring page information should reflect the same.
    author: wwei
    """


    def test_AppVerificationUserdefinedSaasApplicationConfiguration(self):
        self.step.genStep("Add a new SaaS Application:")
        self.addUserdefinedSaasApplication()

        self.step.genStep("Verify the newly added userdefine SaaS on GMS")
        userdefine_saas=getGmsRestSession("applicationDefinition/saasClassification?resourceKey=userDefined")
        str=userdefine_saas['25001']['application']
        assert_true(str,'Ecorg')

        self.step.genStep("Synchronize appliance configuration.")
        self.synchronizeApplianceConfiguration()
        time.sleep(90)

        self.step.genStep("Verify that the user defined SaaS app is reflected in the appliances when the enable SaaS optimization is checked in.")
        self.enableApplianceSaasOptimization()

        spa_saas_data=applianceGet("cloudApplications/config")
        str2=spa_saas_data['application']['25001']['app_name']
        assert_true(str2, 'Ecorg')

        self.step.genStep("Enable a userdefined saas app's optimize")
        flag=True
        self.changeSaasAppOptimizeOnAppliance(flag)

        self.step.genStep("check the enabled userdefined saas application on monitoring")
        monitoring_data=applianceGet("cloudApplications/monitor")
        monitoring_str=monitoring_data['subnets'][0]['application']
        assert_true(monitoring_str,'Ecorg')

        self.step.genStep("Delete the User defined SaaS app from the Application Definitions page")
        self.deleteGmsUserdefinedSaasApplication()

        self.step.genStep("Disable a userdefined saas app's optimize")
        flag2 = False
        self.changeSaasAppOptimizeOnAppliance(flag2)

        self.step.genStep("check the disable userdefined saas application on monitoring")
        monitoring_data2= applianceGet("cloudApplications/monitor")
        assert_false(len(monitoring_data2['subnets']))

        self.step.genStep("Synchronize appliance configuration.")
        self.synchronizeApplianceConfiguration()

        time.sleep(320)
        spa_saas_data2= applianceGet("cloudApplications/config")
        assert_false('25001' in list(spa_saas_data2['application'].keys()))
        time.sleep(1)


    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




