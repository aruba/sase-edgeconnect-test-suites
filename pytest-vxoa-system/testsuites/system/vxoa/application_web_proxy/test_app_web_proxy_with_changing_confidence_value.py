import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_with_changing_confidence_value
]
class TestWebProxyWithChangingConfidenceValue(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41544: ILRM,change confidence values when proxy detected
    author: Roxanne
    """
    def init(self):
        self.domain = "www.runoob.com"
        self.domain_name = "RunoobUserDefined"
        self.local_app = "RunoobUserDefined"
        self.web_app = "RunoobUserDefined"
        self.local_domain = self.drive_data['domain'][1]

    def configPolicy(self):
        self.createAppDefinition()
        self.updateAppDefinition()
        self.configACLPolicy()
        self.configOverlay()

    def updateAppDefinition(self):
        self.step.genStep("Update DPI: Celerra confidence to 50")
        dpi_data = {"appType": 5,
                    "mid": 113,
                    "flowType": "MF",
                    "name": "Celerra",
                    "description": "Discontinued NAS service by EMC.  TCP: 5085, 8888.",
                    "priority": 50,
                    "disabled": False}
        postGmsRestSession(GmsRestURL.APP_DEFINITION_METER_FLOW_POST, dpi_data)

    def configACLPolicy(self):
        self.deleteAllACLPolicies()
        for i, sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s" % (self.acl_name, app))
            sess.execute('access-list %s 10 permit matchstr application:%s' % (self.acl_name, self.domain_name))
        time.sleep(3)

    def createAppDefinition(self):
        self.step.genStep("Create custom application definition for the webserver domain.")
        domain_name_data = {
            "appType": "3",
            "domain": self.domain,
            "name": self.domain_name,
            "description": "Create custom application definition",
            "priority": 100,
            "disabled": False
        }
        postGmsRestSession(GmsRestURL.APP_DEFINITION_DOMAIN_NAME_POST % self.domain, domain_name_data)
        self.verifyAppDefinitionOnGMS()
        self.verifyAppDefinitionOnAppliance()

    def verifyAppDefinitionOnGMS(self, confidence=100):
        self.step.genStep(
            "The custom application definition with type Domain Name is added successfully on GMS.")
        resourceKey = "userDefined"
        domainnameConfig = getGmsRestSession(GmsRestURL.APP_DEFINITION_DOMAIN_NAME_GET % resourceKey)
        self.step.genInfo("domainnameConfig: %s" % domainnameConfig)
        assert_equal(domainnameConfig[0]['domain'], self.domain)
        assert_equal(domainnameConfig[0]['priority'], confidence)
        time.sleep(5)

    def verifyAppDefinitionOnAppliance(self, confidence=100):
        applianceCliToShell(self.spsessions[0])
        flag = 0
        for i in range(15):
            self.step.genInfo("---------Loop %s" % i)
            self.step.genInfo("Find Domain %s|%s|%s" % (self.domain, self.domain_name, confidence))
            cmd_cd = "grep '%s|%s|%s' /var/opt/tms/dnsClassification/dnsClassification" % (self.domain, self.domain_name, confidence)
            response = self.spsessions[0].execute(cmd_cd)
            if response.strip() == "":
                    self.step.genInfo('Domain was not found, wait for 10 seconds.')
                    time.sleep(10)
                    continue
            else:
                    flag = 1
                    break
        applianceShellToCli(self.spsessions[0])
        assert_true(flag == 1)

    def deleteAppDefinition(self):
        self.step.genStep("Delete the new application definition on GMS.")
        deleteGmsRestSession(GmsRestURL.APP_DEFINITION_DOMAIN_NAME_POST % self.domain)

    def changeConfidenceValue(self):
        self.step.genStep("Change custom application definition confidence to 30")
        resourceKey = "userDefined"
        domain_name_data = getGmsRestSession(GmsRestURL.APP_DEFINITION_DOMAIN_NAME_GET % resourceKey)
        domain_name_data[0]["priority"] = 30
        postGmsRestSession(GmsRestURL.APP_DEFINITION_DOMAIN_NAME_POST % self.domain, domain_name_data[0])
        self.verifyAppDefinitionOnGMS(30)
        self.verifyAppDefinitionOnAppliance(30)

    def restoreDefaultAppDefinition(self):
        self.step.genStep("Restore DPI: Celerra confidence to 100")
        dpi_data = {"appType": 5,
                    "mid": 113,
                    "flowType": "MF",
                    "name": "Celerra",
                    "description": "Discontinued NAS service by EMC.  TCP: 5085, 8888.",
                    "priority": 100,
                    "disabled": False}
        postGmsRestSession(GmsRestURL.APP_DEFINITION_METER_FLOW_POST, dpi_data)

    def after(self):
        self.deleteAppDefinition()
        self.restoreDefaultAppDefinition()

    def verifyFlowAfterChangeConfidence(self, exp_application, dst_ip, port, exp_priority):
        details = self.getFlowDetailRest(self.tgb['datapath_ip'], dst_ip, port, exp_application, self.sps[1])

        act_priority = details['General']['Route']['Priority in Map']
        self.step.genInfo("Verify flow details-Priority in Map: Actual: %s, Expected: %s." % (act_priority, exp_priority))
        assert_equal(act_priority, exp_priority)

        act_detected = details['General']['Stats']['Web Proxy Detected']

        self.step.genInfo("Verify flow details-Web Proxy Detected: Actual: %s, Expected: %s." % (act_detected, 'Yes'))
        assert_equal(act_detected, 'Yes')

    def test_app_web_proxy_with_changing_confidence_value(self):
        self.configPolicy()
        self.before()
        self.clearFlows()
        self.sendTrafficThroughLocalProxyServer()

        self.step.genStep("Wait for flow reclassify to happen")
        appliancePostBySp(RestURL.FLOW_RECLASSIFICATION, {"spIds": []}, self.sps[1])
        time.sleep(3)
        self.verifyFlow(self.local_app, self.localproxyhost, self.localproxyport, self.sps[1], True, True)
        self.abortTraffic()

        self.sendTrafficThroughLocalProxyServer(False)
        self.step.genStep("Wait for flow reclassify to happen")
        appliancePostBySp(RestURL.FLOW_RECLASSIFICATION, {"spIds": []}, self.sps[1])
        time.sleep(3)

        self.verifyFlow(self.web_app, self.webproxyhost, self.webproxyport, self.sps[1], True, True)

        self.abortTraffic()

        self.changeConfidenceValue()

        self.local_app = self.drive_data['application'][1]
        self.web_app = self.drive_data['application'][1]
        self.clearFlows()
        self.sendTrafficThroughLocalProxyServer()

        self.step.genStep("Wait for flow reclassify to happen")
        appliancePostBySp(RestURL.FLOW_RECLASSIFICATION, {"spIds": []}, self.sps[1])
        time.sleep(3)

        self.verifyFlowAfterChangeConfidence(self.local_app, self.localproxyhost, self.localproxyport, 'default')

        self.abortTraffic()

        self.sendTrafficThroughLocalProxyServer(False)

        self.step.genStep("Wait for flow reclassify to happen")
        appliancePostBySp(RestURL.FLOW_RECLASSIFICATION, {"spIds": []}, self.sps[1])
        time.sleep(10)

        self.verifyFlowAfterChangeConfidence(self.web_app, self.webproxyhost, self.webproxyport, 'default')

        self.abortTraffic()
        self.after()

