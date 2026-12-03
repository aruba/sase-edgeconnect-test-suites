import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_application_user_defined_saas_application,
    pytest.mark.test_app_verification_userdefined_saas_classification_on_ipaddress
]
class TestAppVerificationUserdefinedSaasClassificationOnIpaddress(SystemVxoaUserdefinedSaasApplicationTemp,TestCase):
    """
    Verification of user defined Saas classification based on IP address:
    1.Enable the user defined saas app for Optimization,ex:ecorg on both the appliances.
    2.From tga execute the curl baidu.com:443 command
    author: wwei
    """

    def test_AppVerificationUserdefinedSaasClassificationOnIpaddress(self):

        self.step.genStep("Add a new SaaS Application:")
        self.addUserdefinedSaasApplicationMode4()

        self.step.genStep("Verify the newly added userdefine SaaS on GMS")
        userdefine_saas=getGmsRestSession("applicationDefinition/saasClassification?resourceKey=userDefined")
        str=userdefine_saas['25001']['application']
        assert_true(str,'Ecorg')

        self.step.genStep("Synchronize appliance configuration.")
        self.synchronizeApplianceConfiguration()
        time.sleep(300)

        self.step.genStep("Verify that the user defined SaaS app is reflected in the appliances when the enable SaaS optimization is checked in.")
        self.enableApplianceSaasOptimization()

        spa_saas_data=applianceGet("cloudApplications/config")
        str2=spa_saas_data['application']['25001']['app_name']
        assert_true(str2, 'Ecorg')

        self.step.genStep("Enable Decrypt-Use CA certificate")
        self.decryptUseCaCertificate()

        self.step.genStep("Enable userdefined saas application of spb's optimize,advertise and rtt_threshold.")
        self.changeSaasOptimizeAdvertiseOnAppliance(True,True,500,otherapp='yes')

        self.step.genStep("Enable userdefined saas application of spa's optimize.")
        self.changeSaasAppOptimizeOnAppliance(True)

        self.step.genStep("on monitor,check userdefined saas application of spb after enable optimize,advertise and rtt_threshold")
        monitoring_data = applianceGet("cloudApplications/monitor",other_app = 'yes')
        monitoring_str = monitoring_data['subnets'][0]['application']
        assert_true(monitoring_str, 'Ecorg')


        self.step.genStep("log on tga and send openssl s_client flows,then check the flows")
        openssl_data=self.tga.execute("openssl s_client -connect <redacted-domain>:443 &")
        time.sleep(5)
        flows_data=applianceGet(RestURL.FLOWS)

        self.step.genStep("check Ecorg and sqasaas in flows")
        target_data=self.verifySaasUserdefinedAppInFlowsParameters(flows_data,"Ecorg","<redacted-domain>")

        #target_data = self.verifySaasUserdefinedAppInFlows(flows_data)















