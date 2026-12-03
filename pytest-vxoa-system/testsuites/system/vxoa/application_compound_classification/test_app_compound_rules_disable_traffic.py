import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.application_compound_classification,
    pytest.mark.test_app_compound_rules_disable_traffic
]
class TestAppCompoundRulesDisableSendTraffic(SystemVxoaAppCompoundClassificationTemp,TestCase):
    """
    VXOA-41372: Disable compound rule and verify
    author: Roxanne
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
        self.either_address_map = ""
        self.src_address_map = ""
        self.dst_address_map = ""

        self.either_geo = self.drive_data['geo_location'][0]
        self.src_geo = ""
        self.dst_geo = ""

        self.interface = ""
        self.dscp = ""

        self.notes = 'verify the compound rule in route-policies'

        self.confidence = 100
        self.policy = 'Route'

    def configPolicy(self):
        self.configRoutePolicy()

    def sendTrafficEmptyAppFlow(self):
        self.pinging(self.drive_data['domain'][1])
        self.__verifyFlowEmpty(self.tga['datapath_ip'], self.drive_data['ip'][2], '0', self.compound_name, self.sps[0])
        pingAbort(self.tga)
        time.sleep(3)

    def __verifyFlowEmpty(self, src_ip, dst_ip, port, app, sp):
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s, app: %s)." % (src_ip, dst_ip, port, app))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo(flows)
        flow = \
            [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])
                             and app == x[3]]
        self.step.genStep("Verify no application: %s flow " % self.compound_name)
        assert_true(flow == [])

    def after(self):
        self.step.genStep('Delete route policy')
        deleteRoutePolicies(self.spsessions[0])

    def test_app_compound_rules_disable_traffic(self):
        self.createAppDefinition()
        self.verifyAppDefinitionOnGMS()
        self.verifyAppDefinitionOnAppliance()
        self.configPolicy()
        self.sendTraffic()
        self.disableAppDefinition()
        self.sendTrafficEmptyAppFlow()