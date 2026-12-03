import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_with_saas_optimization
]
class TestWebProxyWithSaasOptimization(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41537:ILRM,check interaction with saas optimization
    author: Roxanne
    """
    def init(self):
        self.application_name = "Office365"
        self.local_domain = "http://login.microsoftonline.com"
        self.web_domain = "https://support.office.com/"
        self.web_app = "Office"

    def configPolicy(self):
        self.configACLPolicy()
        self.configOverlay()
        self.enableBoostLicense()
        self.enableSaaSOptimization()
        self.enableSaasApplication()
        self.configOptMap()

    def enableSaaSOptimization(self):
        for i in range(2):
            self.spsessions[i].execute("no cli session paging enable")
            output = self.spsessions[i].execute("show running-config")
            if "saas enable" in output:
                self.step.genStep('We have enabled SaaS optimization on both appliances.')
                continue
            self.step.genStep('Using CLI command to enable SaaS optimization on both appliances.')
            self.spsessions[i].execute("saas enable")
            self.spsessions[i].execute("write memory")
        time.sleep(6)

    def __disableSaaSServices(self):
        self.step.genStep('Using CLI command to disable SaaS optimization on both appliances.')
        for i, sess in enumerate(self.spsessions):
            sess.execute("saas disable")
            sess.execute("write memory")

    def configOptMap(self):
        # Configure Optimization Policy on both appliances:
        # Application: https
        # TCP Accel: True
        # Protocol Accel: ssl
        self.step.genStep('Add Optimization policy on both appliances.')
        for i, sess in enumerate(self.spsessions):
            deleteOptPolicies(sess)
            sess.execute('opt-map map1 10 match protocol ip any-ipv4 any-ipv4 app Office365 dscp any vlan any')
            sess.execute('opt-map map1 10 set protocol-specific ssl network-memory balanced payload enable header enable tcp enable')
        time.sleep(6)

    def enableBoostLicense(self):
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep("Enable boost license on Appliance %s" % app)
            sess.execute('system eclicense boost bandwidth 500')
            sess.execute('system eclicense boost enable')

    def disableBoostLicense(self):
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep("Disable boost license on Appliance %s" % app)
            sess.execute('system eclicense boost disable')

    def enableSaasApplication(self):
        for app in ['no', 'yes']:
            appName = 'A' if app == 'no' else 'B'
            self.step.genInfo('Cloud application config in appliance %s' % appName)
            for i in range(10):
                self.step.genStep('Loop [%s]----Get Cloud Application' % (i))
                allCloudRes = applianceGet(RestURL.CLOUD_APPLICATIONS_CONFIG, app)
                if allCloudRes != {} and 'application' in allCloudRes:
                    self.optionOffice365(allCloudRes, app)
                    break
                else:
                    self.step.genInfo('Wait for 1 seconds')
                    time.sleep(1)

    def optionOffice365(self, allCloudRes, app):
        self.step.genStep('Using Rest API to option Office365 in optimization table')
        countFlag = 0
        for appNum in allCloudRes['application']:
            if allCloudRes['application'][appNum]['app_name'] in ["Office365", "Office365Exchange"]:
                json_data = {"num_pings": allCloudRes['num_pings'],
                             "application": [{"domain": allCloudRes['application'][appNum]['domain'],
                                              "self": allCloudRes['application'][appNum]['self'],
                                              "ssl_enabled": allCloudRes['application'][appNum]['ssl_enabled'],
                                              "enabled": True,
                                              "app_name": allCloudRes['application'][appNum]['app_name'], "ports": "",
                                              "client_enabled": True,
                                              "rtt_threshold": allCloudRes['application'][appNum]['rtt_threshold'],
                                              "user_modified": allCloudRes['application'][appNum]['user_modified']}],
                             "rtt_interval": allCloudRes['rtt_interval'],
                             "enable": True,
                             "user_modifed": allCloudRes['user_modifed']
                             }
                res = appliancePost(RestURL.CLOUD_APPLICATIONS_CONFIG, json_data, app)
                assert_equal(res, "Successfully applied SaaS Optimization changes")
                countFlag = 1
        if countFlag == 0:
            assert_true(False, "Couldn't find Office365 in the optimization table")

    def after(self):
        self.__disableSaaSServices()
        self.disableBoostLicense()

    def test_app_web_proxy_with_saas_optimization(self):
        self.local_app=self.drive_data['application'][0]
        self.systemVxoaAppWebProxyTemp()

