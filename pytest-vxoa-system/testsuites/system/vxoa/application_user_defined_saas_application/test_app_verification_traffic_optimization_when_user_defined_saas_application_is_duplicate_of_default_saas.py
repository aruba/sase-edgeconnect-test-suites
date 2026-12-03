import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_application_user_defined_saas_application
]
class TestAppVerificationTrafficOptimizationWhenUserDefinedSaasApplicationIsDuplicateOfDefaultSaas(SystemVxoaUserdefinedSaasApplicationTemp, TestCase):
    """
    Verification of traffic optimization when User defined saas application is duplicate of default saas application
    1.Configure a User defined saas app with the exact duplicate of the standard saas app(example,Adobe with "adobe.com" and the same set of
      IP addressed).
    2.From "TGA" initiate https traffic to the user defined saas site.
    author: wwei
    """

    def test_AppVerificationTrafficOptimizationWhenUserDefinedSaasApplicationIsDuplicateOfDefaultSaas(self):

        self.step.genStep("Add a new SaaS Application:")
        self.addUserdefinedSaasApplicationMode3("AtheTest","AtheTest","*.athenahealth.com")

        self.step.genStep("Verify the newly added userdefine SaaS on GMS")
        userdefine_saas = getGmsRestSession("applicationDefinition/saasClassification?resourceKey=userDefined")
        str = userdefine_saas['25001']['application']
        assert_true(str, 'AtheTest')

        self.step.genStep("Synchronize appliance configuration.")
        self.synchronizeApplianceConfiguration()
        time.sleep(300)

        self.step.genStep("Verify that the user defined SaaS app is reflected in the appliances when the enable SaaS optimization is checked in.")
        self.enableApplianceSaasOptimization()

        spa_saas_data = applianceGet("cloudApplications/config")
        str2 = spa_saas_data['application']['25001']['app_name']
        assert_true(str2, 'AtheTest')

        self.step.genStep("on spa and spb,enable decrypt-use ca certificate and built-in certificate")
        self.decryptUseCaCertificate()

        self.step.genStep("Enable userdefined saas application(AtheTest) of spb's optimize,advertise and rtt_threshold.")
        self.appName="AtheTest"
        self.changeSaasOptimizeAdvertiseOnAppliance(True, True, 500, otherapp='yes',appName=self.appName)

        self.step.genStep("Enable userdefined saas application(AtheTest) of spa's optimize.")
        self.changeSaasAppOptimizeOnAppliance(True,appName=self.appName)

        self.step.genStep("Enable Athenahealth of spb's optimize,advertise and rtt_threshold.")
        self.appName = "AthenaHealth"
        self.changeSaasOptimizeAdvertiseOnAppliance(True, True, 500, otherapp='yes',appName=self.appName)

        self.step.genStep("Enable Athenahealth of spa's optimize.")
        self.changeSaasAppOptimizeOnAppliance(True,appName=self.appName)


        self.step.genStep("on monitor,check userdefined saas application of spb after enable optimize,advertise and rtt_threshold")
        monitoring_data = applianceGet("cloudApplications/monitor", other_app='yes')
        monitoring_str = monitoring_data['subnets'][0]['application']
        assert_true(monitoring_str,'AtheTest')


        self.step.genStep("log on tga and send openssl s_client flows,then check the flows")
        openssl_data = self.tga.execute("openssl s_client -connect athenahealth.com:443 &")
        time.sleep(20)
        flows_data = applianceGet(RestURL.FLOWS)

        self.step.genStep("check Ecorg in flows")
        target_data = self.verifySaasUserdefinedAppInFlowsParameters(flows_data,"AtheTest",(lab_credentials.get('ip_2165')))

        self.step.genStep("verify TCP Acceleration Status and SSL Acceleration Status in flow details")
        self.verifyTcpAndSslAccelerationStatusInFlowdetails(target_data, "Yes", "No")




    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            self.step.genStep("delete userdefined saas application on gms")
            self.deleteGmsUserdefinedSaasApplication()
            self.synchronizeApplianceConfiguration()

            self.step.genStep("Restore Athenahealth of spb's optimize,advertise and rtt_threshold.")
            self.appName = "AthenaHealth"
            self.changeSaasOptimizeAdvertiseOnAppliance(False, False, 10, otherapp='yes',appName=self.appName)

            self.step.genStep("Disable Athenahealth of spa's optimize.")
            self.changeSaasAppOptimizeOnAppliance(False,appName=self.appName)
            time.sleep(300)

            spa_saas_data2 = applianceGet("cloudApplications/config")
            assert_false('25001' in list(spa_saas_data2['application'].keys()))
            time.sleep(1)
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)














