import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_application_user_defined_saas_application,
    pytest.mark.test_app_verification_userdefined_saas_optimization_is_not_successful_rtt_from_tunnel_peer,
    pytest.mark.skip()
]
class TestAppVerificationUserdefinedSaasOptimizationIsNotSuccessfulRttFromTunnelPeer(SystemVxoaUserdefinedSaasApplicationTemp,TestCase):
    """
    Verify that user defined saas optimization is not successful if the rtt from the tunnel peer is higher than that of value
    computed locally:
    1.Enable the user defined saas app for optimization,ecorg on both the appliances
    2.on wanem introduce delay on the tunnel with network emulator(qc disc) for 50 ms
    3.configure the rtt value to 100ms(example) for the user defined saas.
    4.from tga initiate https traffic to the user defined saas site.
    author: wwei
    """

    def test_AppVerificationUserdefinedSaasOptimizationIsNotSuccessfulRttFromTunnelPeer(self):
        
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

        self.step.genStep("on spa and spb,enable decrypt-use ca certificate and built-in certificate")
        self.decryptUseCaCertificate()

        self.step.genStep("Enable userdefined saas application of spb's optimize,advertise and rtt_threshold.")
        self.changeSaasOptimizeAdvertiseOnAppliance(True,True,500,otherapp='yes')

        self.step.genStep("Enable userdefined saas application of spa's optimize.")
        self.changeSaasAppOptimizeOnAppliance(True)

        self.step.genStep("on monitor,check userdefined saas application of spb after enable optimize,advertise and rtt_threshold")
        monitoring_data = applianceGet("cloudApplications/monitor", other_app = 'yes')
        monitoring_str = monitoring_data['subnets'][0]['application']
        assert_true(monitoring_str, 'Ecorg')

        self.step.genStep("log on spa,in the shell mode,send command tunbug hs and check active domains.")
        applianceCliToShell(self.spsessions[0])
        data_activeDomains=self.spsessions[0].execute("tunbug hs")
        applianceShellToCli(self.spsessions[0])
        test_data=' '.join(data_activeDomains.split())
        b=re.findall(r'\*.baidu.com',test_data)
        assert_true('*.baidu.com' in b)


        self.step.genStep("On wanem introduce delay on the tunnel with network emulator for 50ms.")
        cfgWanDelayLoss(self.wanem,"4000 4000 0 0","4000 4000 0 0")

        self.step.genStep("verify the rtt value computed by the vxa is lower than the rtt value advertised by vxb.")
        self.step.genStep("get rtt value computed by the vxb.")
        rtt_vxb=self.getSpbMinValueOfRtt()

        self.step.genStep("get rtt value computed by the vxa.")
        rtt_vxa=self.getSpaMinValueOfRtt(rtt_vxb)

        self.step.genStep("log on tga and send openssl s_client flows,then check the flows")
        openssl_data=self.tga.execute("openssl s_client -connect baidu.com:443 &")
        time.sleep(20)
        flows_data=applianceGet(RestURL.FLOWS)

        self.step.genStep("check Ecorg and sqasaas in flows")
        target_data=self.verifySaasUserdefinedAppInFlows(flows_data)

        self.step.genStep("verify TCP Acceleration Status and SSL Acceleration Status in flow details")
        self.verifyTcpAndSslAccelerationStatusInFlowdetails(target_data,"No","No")















