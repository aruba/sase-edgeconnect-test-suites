import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_application_user_defined_saas_application,
    pytest.mark.test_app_verify_traffic_flow_when_saas_optimization_is_disabled_during_active_flow
]
class TestAppVerifyTrafficFlowWhenSaasOptimizationIsDisabledDuringActiveFlow(SystemVxoaUserdefinedSaasApplicationTemp,TestCase):
    """
    Verify traffic flow when saas optimization is disabled during active flow of application data
    1.Enable the user defined saas app for Optimization on both the appliances
    2.From tga initiate https traffic to the user defined saas site.
    3.Disable saas optimization of the uda when the session is active.
    author: wwei
    """

    def test_TestAppVerifyTrafficFlowWhenSaasOptimizationIsDisabledDuringActiveFlow(self):

        self.step.genStep("Add a new SaaS Application:")
        self.addUserdefinedSaasApplicationMode4("Ecorg","Ecorg","*.<redacted-domain>")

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

        self.step.genStep("on spa and spb,enable decrypt-use ca certificate and built-in certificate")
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

        self.step.genStep("check Ecorg and sqasaas in flows")
        target_data = self.verifySaasUserdefinedAppInFlowsParameters(flows_data,"Ecorg",(lab_credentials.get('ip_2165')))

        self.step.genStep("verify TCP Acceleration Status and SSL Acceleration Status in flow details")
        self.verifyTcpAndSslAccelerationStatusInFlowdetails(target_data,"yes","No")

        self.step.genStep("Disable SaaS Optimization of the user defined application(Ecorg) when the session is active")
        self.changeSaasAppOptimizeOnAppliance(False)
        self.changeSaasOptimizeAdvertiseOnAppliance(False, True, 500, otherapp='yes')

        self.step.genStep("reset the flow")
        data={"spIds":[target_data[0]]}
        appliancePost("flowsReset",data)


        self.step.genStep("log on tga and send openssl s_client flows,then check the flows")
        openssl_data = self.tga.execute("openssl s_client -connect <redacted-domain>:443 &")
        time.sleep(5)
        flows_data = applianceGet(RestURL.FLOWS)

        self.step.genStep("check flows")
        target_data = self.verifySaasUserdefinedAppInFlowsParameters(flows_data, "Ecorg",self.reachableIp_9)

        self.step.genStep("verify TCP Acceleration Status and SSL Acceleration Status in flow details")
        self.verifyTcpAndSslAccelerationStatusInFlowdetails(target_data, "No", "No")
















