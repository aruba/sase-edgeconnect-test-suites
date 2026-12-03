import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_application_user_defined_saas_application,
    pytest.mark.test_app_verification_userdefined_saas_classification_on_domain_names
]
class TestAppVerificationUserdefinedSaasClassificationOnDomainNames(SystemVxoaUserdefinedSaasApplicationTemp,TestCase):
    """
    Verification of user defined saas classification based on domain names:
    1.Enable the user defined saas app for optimization,ecorg on both the appliances.
    2.Verify the domain names of the user defined saas app is listed in the active domains.
    3.From tga execute the www.baidu.com commmand
    author: wwei
    """

    def test_AppVerificationUserdefinedSaasClassificationOnDomainNames(self):

        self.step.genStep("Add a new SaaS Application:")
        ecorg_list = [{"subnet": self.subnet_9, "reachableIp": self.reachableIp_9, "pingMethod": "TCP", "pingPort": 443}]
        self.addUserdefinedSaasApplicationCustom("Ecorg", "Ecorg", "*.<redacted-domain>",ecorg_list, self.saasid)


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

        self.step.genStep("log on spa,in the shell mode,send command tunbug hs and check active domains.")
        applianceCliToShell(self.spsessions[0])
        data_activeDomains=self.spsessions[0].execute("tunbug hs")
        applianceShellToCli(self.spsessions[0])
        test_data=' '.join(data_activeDomains.split())
        b=re.findall(r'\*.<redacted-domain>',test_data)
        assert_true('*.<redacted-domain>' in b)


        self.step.genStep("log on tga and send openssl s_client flows,then check the flows")
        openssl_data=self.tga.execute("openssl s_client -connect <redacted-domain>:443 &")
        time.sleep(5)
        flows_data=applianceGet(RestURL.FLOWS)

        self.step.genStep("check Ecorg and <redacted-domain> in flows")
        target_data=self.verifySaasUserdefinedAppInFlowsParameters(flows_data,"Ecorg","<redacted-domain>")

        #target_data = self.verifySaasUserdefinedAppInFlows(flows_data)














