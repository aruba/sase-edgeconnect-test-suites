import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_application_user_defined_saas_application,
    pytest.mark.test_app_verify_appliance_computes_roundtrip_time_with_different_rtt_ping_interfaces
]
class TestAppVerifyApplianceComputesRoundtripTimeWithDifferentRttPingInterfaces(SystemVxoaUserdefinedSaasApplicationTemp,TestCase):
    """
    Verify if appliance computes the Round-Trip Time with the different rtt ping interfaces
    1.Enable the User defined saas sites on the appliances for optimize and advertise
    2.select the RTT ping interfaces apart from the default one.
    3.Repeat the tests with different rtt ping interfaces.
    author: wwei
    """

    def test_AppVerifyApplianceComputesRoundtripTimeWithDifferentRttPingInterfaces(self):

        address_list=[{"subnet":self.subnet_9,"reachableIp":self.reachableIp_9,"pingMethod":"TCP","pingPort":443}]

        self.step.genStep("Add a new SaaS Application:")
        self.addUserdefinedSaasApplicationCustom("Ecorg","Ecorg","*.<redacted-domain>",address_list,self.saasid)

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

        self.step.genStep("Enable userdefined saas application of spa's optimize.")
        self.changeSaasAppOptimizeOnAppliance(True)

        self.step.genStep("set default rtt ping interface is wan0")
        self.enableApplianceSaasOptimizationCustom(True,"wan0")
        self.enableApplianceSaasOptimizationCustom(True, "wan0",'yes')

        self.step.genStep("Enable userdefined saas application of spb's optimize,advertise and rtt_threshold.")
        self.changeSaasOptimizeAdvertiseOnAppliance(True, True, 500, otherapp='yes')
        time.sleep(10)

        self.step.genStep("on monitor,check rtt ping")
        monitoring_data = applianceGet("cloudApplications/monitor", other_app='yes')
        monitoring_str = monitoring_data['subnets'][0]['rtt']
        assert_equal(monitoring_str,9998)

        self.step.genStep("Disable userdefined saas application of spb's optimize,advertise and rtt_threshold.")
        self.changeSaasOptimizeAdvertiseOnAppliance(False,False, 500, otherapp='yes')

        self.step.genStep("set default rtt ping interface is default")
        self.enableApplianceSaasOptimizationCustom(True, "none")
        self.enableApplianceSaasOptimizationCustom(True, "none", 'yes')

        self.step.genStep("Enalbe userdefined saas application of spb's optimize,advertise and rtt_threshold.")
        self.changeSaasOptimizeAdvertiseOnAppliance(True,True, 500, otherapp='yes')

        self.step.genStep("on monitor,check rtt ping")
        monitoring_data2 = applianceGet("cloudApplications/monitor", other_app='yes')
        monitoring_str2 = monitoring_data2['subnets'][0]['rtt']


        self.step.genStep("log on spa,in the shell mode,send command tunbug hs and check active domains.")
        applianceCliToShell(self.spsessions[0])
        data_activeDomains=self.spsessions[0].execute("tunbug hs")
        applianceShellToCli(self.spsessions[0])
        test_data=' '.join(data_activeDomains.split())
        b=re.findall(r'\*.<redacted-domain>',test_data)
        assert_true('*.<redacted-domain>' in b)
















