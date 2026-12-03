import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_application_user_defined_saas_application,
    pytest.mark.test_app_verification_traffic_optimization_when_domain_names_not_configured_in_application
]
class TestAppVerificationTrafficOptimizationWhenDomainNamesNotConfiguredInApplication(SystemVxoaUserdefinedSaasApplicationTemp,TestCase):
    """
    Verification of traffic optimization when domain names are not configured in the application definition
    1.Configure a user defined saas with the domain names and IP address/subnet.
    2.From tga initiate a saas traffic matching the IP address only.
    author: wwei
    """

    def test_AppVerificationTrafficOptimizationWhenDomainNamesNotConfiguredInApplication(self):

        self.step.genStep("Add a new SaaS Application:")
        self.addUserdefinedSaasApplication(domain="*.orange.com")

        self.step.genStep("Verify the newly added userdefine SaaS on GMS")
        userdefine_saas = getGmsRestSession("applicationDefinition/saasClassification?resourceKey=userDefined")
        str = userdefine_saas['25001']['application']
        assert_true(str,'Ecorg')

        self.step.genStep("Synchronize appliance configuration.")
        self.synchronizeApplianceConfiguration()
        time.sleep(320)

        self.step.genStep("Verify that the user defined SaaS app is reflected in the appliances when the enable SaaS optimization is checked in.")
        self.enableApplianceSaasOptimization()

        spa_saas_data = applianceGet("cloudApplications/config")
        str2 = spa_saas_data['application']['25001']['app_name']
        assert_true(str2, 'Ecorg')

        self.step.genStep("on spa and spb,enable decrypt-use ca certificate and built-in certificate")
        self.decryptUseCaCertificate()

        self.step.genStep("Enable userdefined saas application of spb's optimize,advertise and rtt_threshold.")
        self.changeSaasOptimizeAdvertiseOnAppliance(True, True, 500, otherapp='yes')

        self.step.genStep("Enable userdefined saas application of spa's optimize.")
        self.changeSaasAppOptimizeOnAppliance(True)

        self.step.genStep("on monitor,check userdefined saas application of spb after enable optimize,advertise and rtt_threshold")
        monitoring_data = applianceGet("cloudApplications/monitor", other_app='yes')
        monitoring_str = monitoring_data['subnets'][0]['application']
        assert_true(monitoring_str, 'Ecorg')

        self.step.genStep("log on spa,in the shell mode,send command tunbug hs and check active domains.")
        applianceCliToShell(self.spsessions[0])
        data_activeDomains = self.spsessions[0].execute("tunbug hs")
        applianceShellToCli(self.spsessions[0])
        test_data = ' '.join(data_activeDomains.split())
        b = re.findall(r'\*.orange.com', test_data)
        assert_true('*.orange.com' in b)

        self.step.genStep("log on tga and send openssl s_client flows,then check the flows")
        openssl_data = self.tga.execute("openssl s_client -connect baidu.com:443 &")
        time.sleep(20)
        flows_data = applianceGet(RestURL.FLOWS)

        self.step.genStep("check Ecorg in flows")
        target_data = self.verifySaasUserdefinedAppInFlows(flows_data)

        self.step.genStep("verify TCP Acceleration Status and SSL Acceleration Status in flow details")
        self.verifyTcpAndSslAccelerationStatusInFlowdetails(target_data, "No", "No")
        self.step.genStep("verify tx action in flow details")
        self.verifyTxActionInFlowdetails(target_data,self.tunnel)















