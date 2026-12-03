import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.application_compound_classification,
    pytest.mark.test_app_compound_rules_flow_reclassification
]
class TestAppCompoundRulesTrafficFlowReclassification(SystemVxoaAppCompoundClassificationTemp,TestCase):
    """
    VXOA-41427: Change the flow reclassification timer and verify that it works with compound apps
    author: Roxanne

    Bug GMS-12138: Auto flow reclassification timer cannot be changed on appliance or orchestartor
    """

    def init(self):
        self.protocol = self.drive_data['protocol'][0]
        self.either_port = self.drive_data['port'][0]
        self.src_port = ""
        self.dst_port = ""

        # ip/subnet <redacted-ip>/32 or <redacted-ip>-220
        self.either_ip = self.drive_data['ip'][0]
        self.src_ip = ""
        self.dst_ip = ""

        # domain: use * in the beginning or end to match everything
        self.either_dns = self.drive_data['domain'][0]
        self.src_dns = ""
        self.dst_dns = ""

        # service
        self.either_address_map = self.drive_data['address_map'][0]
        self.src_address_map = ""
        self.dst_address_map = ""

        self.either_geo = self.drive_data['geo_location'][0]
        self.src_geo = ""
        self.dst_geo = ""

        self.interface = ""
        self.dscp = ""

        self.notes = 'verify flow reclassification timer works with compound rules'

        self.confidence = 100

        self.periodValue = 50

    def configFlowReclassificationPeriod(self):
        self.step.genInfo('Get the OverlaysManagerSettings data')
        curData = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        autoReclassifySettings = {'autoReclassifyValues': self.periodValue}
        self.step.genStep('Set flow re-classify period to %s on Orchestrator' % self.periodValue)
        for key, d in list(autoReclassifySettings.items()):
            curData[key] = d
        self.step.genInfo(postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, curData))
        time.sleep(90)

    def checkFlowReclassificationPeriodOnAppliance(self):
        self.step.genStep('Check flow re-classify period: %s is applied to the appliance' % self.periodValue)
        flag = False
        for i in range(10):
            rest_system = applianceGet(RestURL.SYSTEM)
            self.step.genInfo("Loop %s---re-classify period in appliance: %s" % (i, rest_system['auto_pol_lookup_intvl']))
            if rest_system['auto_pol_lookup_intvl'] == self.periodValue:
                flag = True
                break
            else:
                time.sleep(5)
        assert_true(flag)

    def verifyAppDefinitionOnAppliance(self, loop=10, exist=True):
        periodValue = self.periodValue
        self.step.genStep(
            "Verify the new/updated application definition with Compound type is applied to the appliance.")
        self.step.genInfo('waiting for sleep: %ss and then check the result' % periodValue)
        time.sleep(periodValue)
        interval = periodValue / loop
        #loop == false
        applianceCliToShell(self.spsessions[0])

        # 10 | WiFiCalling | 100 | protocol:udp, either_port:4500, either_dns:*wo.vzwwo.com
        # 20 | test | 5 | protocol:63, either_port:20 - 30, either_ip:<redacted-ip> - 220, either_dns:*google.it, either_geo:Australia
        cmd = "cat %s" % self.compound_file
        flag = False
        self.step.genInfo('interval: %s' % interval)
        for i in range(loop):
            response = self.spsessions[0].execute(cmd)
            lines = response.splitlines()
            self.step.genInfo(lines)
            lines_count = len(lines)
            rows = []
            for j in range(lines_count):
                row = lines[j].split("|")
                rows.append(row[1:3])
            self.step.genInfo(rows)
            self.step.genInfo([self.compound_name, self.confidence])
            flag = ([self.compound_name, str(self.confidence)] in rows) == exist
            if flag:
                if exist:
                    self.step.genInfo(
                        "The new/updated app definition %s is in compound file: %s " % (
                        self.compound_name, self.compound_file))
                else:
                    self.step.genInfo(
                        "The new/updated app definition %s is not in compound file: %s " % (
                        self.compound_name, self.compound_file))
                break
            else:
                time.sleep(interval)

        applianceShellToCli(self.spsessions[0])
        assert_true(flag)

    def after(self):
        self.step.genInfo("Restore flow re-classify period to default value: 60")
        self.periodValue = 60
        self.configFlowReclassificationPeriod()

    def test_app_compound_rules_flow_reclassification(self):
        self.configFlowReclassificationPeriod()
        self.checkFlowReclassificationPeriodOnAppliance()
        self.createAppDefinition()
        self.verifyAppDefinitionOnGMS()
        self.verifyAppDefinitionOnAppliance()
        self.disableAppDefinition()
