import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_with_custom_application_definition
]
class TestWebProxyWithCustomApplicationDefinition(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41538:ILRM,check interaction with built-in and user defined applications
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

    def verifyAppDefinitionOnGMS(self):
        self.step.genStep(
            "The custom application definition with type Domain Name is added successfully on GMS.")
        resourceKey = "userDefined"
        domainnameConfig = getGmsRestSession(GmsRestURL.APP_DEFINITION_DOMAIN_NAME_GET % resourceKey)
        self.step.genInfo("domainnameConfig: %s" % domainnameConfig)
        assert_equal(domainnameConfig[0]['domain'], self.domain)
        time.sleep(5)

    def verifyAppDefinitionOnAppliance(self):
        applianceCliToShell(self.spsessions[0])
        flag = 0
        for i in range(20):
            self.step.genInfo("---------Loop %s" % i)
            self.step.genInfo("Find Domain %s|%s" % (self.domain, self.domain_name))
            cmd_cd = "grep '%s|%s' /var/opt/tms/dnsClassification/dnsClassification" % (self.domain, self.domain_name)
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

    def after(self):
        self.deleteAppDefinition()
        self.restoreDefaultAppDefinition()

    def verifyFlow(self, exp_application, dst_ip, port, sp, enableSnooping=True, useProxy=True):
        # Pawan:You have to wait for flow reclassify to happen because http snooping is not first packet classification.
        # Rupak Sahu: As Pawan mentioned, this seems to be working as expected. When accessed through proxy,
        # the domain name classification is always during the first TCP data packet exchange.
        # We will not be able to get the actual domain name when the first syn packet is sent to proxy
        # and so it will not match the ACL.

        self.step.genStep("Wait for flow reclassify to happen ")
        appliancePostBySp(RestURL.FLOW_RECLASSIFICATION, {"spIds": []}, sp)
        time.sleep(3)

        details = self.getFlowDetailRest(self.tgb['datapath_ip'], dst_ip, port, exp_application, sp)
        if 'Priority in Map (ACL)' in details['General']['Route']:
            act_priority = details['General']['Route']['Priority in Map (ACL)']
        else:
            act_priority = details['General']['Route']['Priority in Map']

        self.step.genInfo(
            "Verify flow details-Priority in Map: Actual: %s, Expected: include 20000 or 200001." % act_priority)
        assert_true("20000" or "20001" in act_priority)

        if self.beyond818:
            act_detected = details['General']['Stats']['Web Proxy Detected']
            if enableSnooping and useProxy:
                self.step.genInfo(
                    "Verify flow details-Web Proxy Detected: Actual: %s, Expected: %s." % (act_detected, 'Yes'))
                assert_equal(act_detected, 'Yes')
            else:
                self.step.genInfo(
                    "Verify flow details-Web Proxy Detected: Actual: %s, Expected: %s." % (act_detected, 'No'))
                assert_equal(act_detected, 'No')

    def test_app_web_proxy_with_custom_application_definition(self):
        self.systemVxoaAppWebProxyTemp()
