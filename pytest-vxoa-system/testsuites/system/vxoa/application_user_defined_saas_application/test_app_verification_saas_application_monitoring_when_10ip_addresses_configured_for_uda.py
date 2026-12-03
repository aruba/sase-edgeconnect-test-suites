import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_application_user_defined_saas_application,
    pytest.mark.test_app_verification_saas_application_monitoring_when_10ip_addresses_configured_for_uda
]
class TestAppVerificationSaasApplicationMonitoringWhen10IpAddressesConfiguredForUda(SystemVxoaUserdefinedSaasApplicationTemp,TestCase):
    """
    Verification of saas application monitoring when 10 ip addresses are configured for a user defined saas application
    1.Configure user defined saas app with domain name and 10 reachable ip address in the ip subnet.
    2.Enable the user defined saas app for optimization
    3.Verify the monitoring page of the saas optimization
    4.From tga initiate https traffic to the user defined saas site
    5.Verify the appliances for high cpu usage and memory leaks
    author: wwei
    """

    def test_AppVerificationSaasApplicationMonitoringWhen10IpAddressesConfiguredForUda(self):
        address_list=[ {"subnet": self.subnet_1, "reachableIp": self.reachableIp_1, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_2, "reachableIp": self.reachableIp_2, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_3, "reachableIp": self.reachableIp_3, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_11, "reachableIp": self.reachableIp_11, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_5, "reachableIp": self.reachableIp_5, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_6, "reachableIp": self.reachableIp_6, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_7, "reachableIp": self.reachableIp_7, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_8, "reachableIp": self.reachableIp_8, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_9, "reachableIp": self.reachableIp_9, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_10, "reachableIp": self.reachableIp_10, "pingMethod": "TCP", "pingPort": 443}, ]

        self.step.genStep("Add a new SaaS Application:")
        self.addUserdefinedSaasApplicationCustom("Ecorg","Ecorg","*.<redacted-domain>",address_list,self.saasid)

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


        self.step.genStep("on monitor.Verify that all the 10 IP address are resolved to their respective location, "
                          "the RTT values are displayed and RTT values advertised if they are less than the configured threshold value.")
        monitoring_data2=applianceGet("cloudApplications/monitor", other_app='yes')
        monitoring_str2 = monitoring_data2['subnets']
        for test in monitoring_str2:
            self.step.genStep("the subnet of uda: %s,advertised: %s"%(test['subnet'],test['advertized']))
            assert_true(test['advertized'],'Yes')


        self.step.genStep("log on tga and send openssl s_client flows,then check the flows")
        openssl_data=self.tga.execute("openssl s_client -connect <redacted-domain>:443 &")
        time.sleep(5)
        flows_data=applianceGet(RestURL.FLOWS)

        self.step.genStep("log on spa and check CPU usage and memory")
        applianceCliToShell(self.spsessions[0])
        vmstat_information=self.spsessions[0].execute("vmstat")
        a = vmstat_information.split()
        self.step.genStep("free memory: %s"%(a[26]))
        self.step.genStep("CPU usage: %s"%(a[35]))
        applianceShellToCli(self.spsessions[0])


        self.step.genStep("check Ecorg in flows")
        target_data = self.verifySaasUserdefinedAppInFlowsParameters(flows_data, "Ecorg",self.reachableIp_9)

        self.step.genStep("verify TCP Acceleration Status and SSL Acceleration Status in flow details")
        self.verifyTcpAndSslAccelerationStatusInFlowdetails(target_data,"Yes","No")


    def tearDown(self):
        try:
            self.step.genStep("delete userdefined saas application on gms")
            self.deleteGmsUserdefinedSaasApplication()
            self.synchronizeApplianceConfiguration()
            time.sleep(300)
            spa_saas_data2 = applianceGet("cloudApplications/config")
            assert_false('25001' in list(spa_saas_data2['application'].keys()))
            time.sleep(1)
            self.step.genStep("Restore changes.")
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)













