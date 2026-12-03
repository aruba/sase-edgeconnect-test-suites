import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_application_user_defined_saas_application,
    pytest.mark.test_app_verification_userdefined_saas_does_not_advertise_subnets
]
class TestAppVerificationUserdefinedSaasDoesNotAdvertiseSubnets(SystemVxoaUserdefinedSaasApplicationTemp,TestCase):
    """
    Verify that user defined saas does not advertise the subnets if the RTT threshold value exceeds the configured value
    1.Enable the user defined saas app for optimization,ecorg on both the appliances
    2.Configure the RTT value to 10ms(example)
    3.From tga initiate https traffic to the user defined saas site.
    """

    def test_AppVerificationUserdefinedSaasDoesNotAdvertiseSubnets(self):

        self.step.genStep("Add a new SaaS Application:")
        self.addUserdefinedSaasApplication()

        self.step.genStep("Verify the newly added userdefine SaaS on GMS")
        userdefine_saas=getGmsRestSession("applicationDefinition/saasClassification?resourceKey=userDefined")
        str=userdefine_saas['25001']['application']
        assert_true(str,'Ecorg')

        self.step.genStep("Synchronize appliance configuration.")
        self.synchronizeApplianceConfiguration()
        time.sleep(320)

        self.step.genStep("Verify that the user defined SaaS app is reflected in the appliances when the enable SaaS optimization is checked in.")
        self.enableApplianceSaasOptimization()

        spa_saas_data=applianceGet("cloudApplications/config")
        str2=spa_saas_data['application']['25001']['app_name']
        assert_true(str2, 'Ecorg')

        self.step.genStep("on spa and spb,enable decrypt-use ca certificate and built-in ca certificate")
        self.decryptUseCaCertificate()

        self.step.genStep("Enable userdefined saas application of spb's optimize,advertise and rtt_threshold.")
        self.changeSaasOptimizeAdvertiseOnAppliance(True,True,15,otherapp='yes')

        self.step.genStep("Enable userdefined saas application of spa's optimize.")
        self.changeSaasAppOptimizeOnAppliance(True)

        self.step.genStep("on monitoring,check userdefined saas application of spb after enable optimize,advertise and rtt_threshold")
        monitoring_data = applianceGet("cloudApplications/monitor",other_app='yes')
        monitoring_str = monitoring_data['subnets'][0]['application']
        assert_true(monitoring_str, 'Ecorg')

        self.step.genStep("log on spa,in the shell mode,send command tunbug hs and check active domains.")
        applianceCliToShell(self.spsessions[0])
        data_activeDomains=self.spsessions[0].execute("tunbug hs")
        applianceShellToCli(self.spsessions[0])
        test_data=' '.join(data_activeDomains.split())
        b=re.findall(r'\*.baidu.com',test_data)
        assert_true('*.baidu.com' in b)

        self.step.genStep("check Ecorg's subnets on spa'routes.")
        self.verifyUserdefinedSaasAppSubnetsOnApplianceRoutes()


        self.step.genStep("log on tga and send openssl s_client flows,then check the flows")
        openssl_data=self.tga.execute("openssl s_client -connect baidu.com:443 &")
        time.sleep(20)
        flows_data=applianceGet(RestURL.FLOWS)

        self.step.genStep("Verify that saas traffic takes the optimal path(either breakout locally or through tunnel to other peer) based on the lower RTT value")
        target_data=self.verifySaasTrafficTakesOptimalPath(flows_data)
        self.step.genStep("the saas traffic is: %s"%(target_data))















