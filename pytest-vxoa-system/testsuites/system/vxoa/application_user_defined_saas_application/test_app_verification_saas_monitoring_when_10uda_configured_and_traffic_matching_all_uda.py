import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_application_user_defined_saas_application,
    pytest.mark.test_app_verification_saas_monitoring_when_10uda_configured_and_traffic_matching_all_uda
]
class TestAppVerificationSaasMonitoringWhen10udaConfiguredAndTrafficMatchingAllUda(SystemVxoaUserdefinedSaasApplicationTemp,TestCase):
    """
    Verification of saas application monitoring when 10 ip addresses are configured for a user defined saas application
    1.Configure 10 user defined saas app with domain names and 10 reachable IP address in the IP subnet of each of the saas app
    2.Enable the user defined saas apps for optimization and advertise on both the appliances
    3.verify the monitoring page of the saas optimization
    4.from tga initiate https traffic to all the user defined saas sites.
    5.verify the appliances for high CPU usage and memory leaks.
    author: wwei
    """

    def test_AppVerificationSaasMonitoringWhen10udaConfiguredAndTrafficMatchingAllUda(self):
        
        ecorg_list = [{"subnet": self.subnet_9, "reachableIp": self.reachableIp_9, "pingMethod": "TCP", "pingPort": 443}]

        baidu_list=[{"subnet": self.subnet_1, "reachableIp": self.reachableIp_1, "pingMethod": "TCP", "pingPort": 443},
         {"subnet": self.subnet_2, "reachableIp": self.reachableIp_2, "pingMethod": "TCP", "pingPort": 443},
         {"subnet": self.subnet_3, "reachableIp": self.reachableIp_3, "pingMethod": "TCP", "pingPort": 443}]

        athenahealth_list = [
            {"subnet": self.subnet_5, "reachableIp": self.reachableIp_5, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_6, "reachableIp": self.reachableIp_6, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_7, "reachableIp": self.reachableIp_7, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_8, "reachableIp": self.reachableIp_8, "pingMethod": "TCP", "pingPort": 443}]

        airwatch_list = [
            {"subnet": self.subnet_10, "reachableIp": self.reachableIp_10, "pingMethod": "TCP", "pingPort": 443}]

        constantcontact_list = [
            {"subnet": self.subnet_11, "reachableIp": self.reachableIp_11, "pingMethod": "TCP", "pingPort": 443}]

        bluejeans_list = [
            {"subnet": self.subnet_12, "reachableIp": self.reachableIp_12, "pingMethod": "TCP", "pingPort": 443}]

        microsoftteams_list = [
            {"subnet": self.subnet_13, "reachableIp": self.reachableIp_13, "pingMethod": "TCP", "pingPort": 443}]

        zhihu_list = [
            {"subnet": self.subnet_14, "reachableIp": self.reachableIp_14, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_14_2, "reachableIp": self.reachableIp_14_2, "pingMethod": "TCP", "pingPort": 443}]

        jd_list = [
            {"subnet": self.subnet_15, "reachableIp": self.reachableIp_15, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_16, "reachableIp": self.reachableIp_16, "pingMethod": "TCP", "pingPort": 443}]

        sina_list = [
            {"subnet": self.subnet_17, "reachableIp": self.reachableIp_17, "pingMethod": "TCP", "pingPort": 443},
            {"subnet": self.subnet_18, "reachableIp": self.reachableIp_18, "pingMethod": "TCP", "pingPort": 443}]


        self.step.genStep("Add uda named Ecorg:")
        self.addUserdefinedSaasApplicationCustom("Ecorg","Ecorg","*.<redacted-domain>",ecorg_list,self.saasid)

        self.step.genStep("Add uda named Baidutest:")
        self.addUserdefinedSaasApplicationCustom("Baidutest", "Baidutest", "*.baidu.com",baidu_list,self.saasid_2)

        self.step.genStep("Add uda named Athenahealthtest:")
        self.addUserdefinedSaasApplicationCustom("Athenahealthtest", "Athenahealthtest", "*.athenahealth.com",athenahealth_list,self.saasid_3)

        self.step.genStep("Add uda named Airwatchtest:")
        self.addUserdefinedSaasApplicationCustom("Airwatchtest", "Airwatchtest", "*.air-watch.com",airwatch_list,self.saasid_4)

        self.step.genStep("Add uda named Constantcontacttest:")
        self.addUserdefinedSaasApplicationCustom("Constantcontacttest", "Constantcontacttest", "*.constantcontact.com", constantcontact_list,self.saasid_5)

        self.step.genStep("Add uda named bluejeanstest:")
        self.addUserdefinedSaasApplicationCustom("Bluejeanstest", "Bluejeanstest", "*.bluejeans.com",bluejeans_list, self.saasid_6)

        self.step.genStep("Add uda named Taobaotest:")
        self.addUserdefinedSaasApplicationCustom("Taobaotest", "Taobaotest", "*.taobao.com", microsoftteams_list,self.saasid_7)

        self.step.genStep("Add uda named Zhihutest:")
        self.addUserdefinedSaasApplicationCustom("Zhihutest", "Zhihutest", "*.zhihu.com",zhihu_list, self.saasid_8)

        self.step.genStep("Add uda named Jdtest:")
        self.addUserdefinedSaasApplicationCustom("Jdtest", "Jdtest", "*.jd.com",jd_list, self.saasid_9)

        self.step.genStep("Add uda named Sinatest:")
        self.addUserdefinedSaasApplicationCustom("Sinatest", "Sinatest", "*.sina.com", sina_list,self.saasid_10)

        appName_list=[self.appName,self.appName_2,self.appName_3,self.appName_4,self.appName_5,self.appName_6,
                      self.appName_7,self.appName_8,self.appName_9,self.appName_10]


        self.step.genStep("Synchronize appliance configuration.")
        self.synchronizeApplianceConfiguration()
        time.sleep(320)

        self.step.genStep("Verify that the user defined SaaS app is reflected in the appliances when the enable SaaS optimization is checked in.")
        self.enableApplianceSaasOptimization()

        self.step.genStep("on spa and spb,enable decrypt-use ca certificate and built-in certificate")
        self.decryptUseCaCertificate()

        for i in appName_list:
            self.step.genStep("Enable uda %s of spb's optimize,advertise and rtt_threshold."%(i))
            self.changeSaasOptimizeAdvertiseOnAppliance(True,True,500,otherapp='yes',appName=i)

            self.step.genStep("Enable uda %s of spa's optimize."%(i))
            self.changeSaasAppOptimizeOnAppliance(True,appName=i)

        self.step.genStep("on monitor,check userdefined saas application of spb after enable optimize,advertise and rtt_threshold")
        monitoring_data = applianceGet("cloudApplications/monitor",other_app = 'yes')
        monitoring_str = monitoring_data['subnets']
        saasid_list=[self.saasid,self.saasid_2,self.saasid_3,self.saasid_4,self.saasid_5,
                     self.saasid_6,self.saasid_7,self.saasid_8,self.saasid_9,self.saasid_10]

        count=0
        for test_str in monitoring_str:
            for saasid_test in saasid_list:
                self.step.genStep("the uda saas_id is: %s"%(test_str['saas_id']))
                if test_str['saas_id']==saasid_test:
                    count=count+1
                    break


        self.step.genStep("log on spa,in the shell mode,send command tunbug hs and check active domains.")
        applianceCliToShell(self.spsessions[0])
        data_activeDomains=self.spsessions[0].execute("tunbug hs")
        applianceShellToCli(self.spsessions[0])
        test_data=' '.join(data_activeDomains.split())
        b=re.findall(r'\*.<redacted-domain>',test_data)
        assert_true('*.<redacted-domain>' in b)

        b_2 = re.findall(r'\*.baidu.com', test_data)
        assert_true('*.baidu.com' in b_2)

        b_3 = re.findall(r'\*.constantcontact.com', test_data)
        assert_true('*.constantcontact.com' in b_3)

        b_4 = re.findall(r'\*.taobao.com', test_data)
        assert_true('*.taobao.com' in b_4)

        b_5 = re.findall(r'\*.zhihu.com', test_data)
        assert_true('*.zhihu.com' in b_5)

        b_6 = re.findall(r'\*.jd.com', test_data)
        assert_true('*.jd.com' in b_6)

        b_7 = re.findall(r'\*.athenahealth.com', test_data)
        assert_true('*.athenahealth.com' in b_7)

        b_8 = re.findall(r'\*.air-watch.com', test_data)
        assert_true('*.air-watch.com' in b_8)

        b_9 = re.findall(r'\*.bluejeans.com', test_data)
        assert_true('*.bluejeans.com' in b_9)

        b_10= re.findall(r'\*.sina.com', test_data)
        assert_true('*.sina.com' in b_10)


        self.step.genStep("on monitor.Verify that all the IP address are resolved to their respective location, "
                          "the RTT values are displayed and RTT values advertised if they are less than the configured threshold value.")
        monitoring_data2=applianceGet("cloudApplications/monitor", other_app='yes')
        monitoring_str2 = monitoring_data2['subnets']
        for test in monitoring_str2:
            self.step.genStep("the subnet of uda: %s ,domain: %s ,and advertise: %s"%(test['subnet'],test['domain'],test['advertized']))
            assert_true(test['advertized'],'Yes')


        domain_list=['<redacted-domain>','baidu.com','athenahealth.com','air-watch.com','constantcontact.com',
                     'bluejeans.com','taobao.com','zhihu.com','jd.com','sina.com']
        for domain_test in domain_list:
            self.step.genStep("log on tga and send openssl s_client flows,then check the flows,the domain is: %s"%(domain_test))
            openssl_data=self.tga.execute("openssl s_client -connect %s:443 &"%(domain_test))

        time.sleep(20)
        flows_data=applianceGet(RestURL.FLOWS)

        self.step.genStep("log on spa and check CPU usage and memory")
        applianceCliToShell(self.spsessions[0])
        vmstat_information=self.spsessions[0].execute("vmstat")
        a = vmstat_information.split()
        self.step.genStep("free memory: %s"%(a[26]))
        self.step.genStep("CPU usage: %s"%(a[35]))
        applianceShellToCli(self.spsessions[0])

        appName_list = [self.appName, self.appName_2, self.appName_3, self.appName_4, self.appName_5, self.appName_6,
                        self.appName_7, self.appName_8, self.appName_9, self.appName_10]

        for appname_test in appName_list:
            self.step.genStep("check uda %s in flows"%(appname_test))
            target_data = self.verifySaasUserdefinedAppInFlowsParameters(flows_data,appname_test,appname_test)

            self.step.genStep("verify TCP Acceleration Status and SSL Acceleration Status in flow details")
            self.verifyTcpAndSslAccelerationStatusInFlowdetails(target_data,"No","No")

        time.sleep(1)


    def tearDown(self):
        try:
            self.step.genStep("delete userdefined saas application on gms")
            saasid_list = [self.saasid, self.saasid_2, self.saasid_3, self.saasid_4, self.saasid_5,
                           self.saasid_6, self.saasid_7, self.saasid_8, self.saasid_9, self.saasid_10]
            for saasid_test in saasid_list:
                self.deleteGmsUserdefinedSaasApplication(saasid=saasid_test)
            self.synchronizeApplianceConfiguration()
            time.sleep(320)
            spa_saas_data2 = applianceGet("cloudApplications/config")
            assert_false('25001' in list(spa_saas_data2['application'].keys()))

            self.step.genStep("Restore changes.")
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)













