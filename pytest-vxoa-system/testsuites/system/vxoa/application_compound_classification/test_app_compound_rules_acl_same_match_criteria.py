import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.application_compound_classification,
    pytest.mark.test_app_compound_rules_acl_same_match_criteria
]
class TestAppCompoundRulesACLSameMatchCriteria(SystemVxoaAppCompoundClassificationTemp,TestCase):
    """
    VXOA-41422: Create a compound rule and access list with same match criteria and verify that both works
    author: Roxanne
    """

    def init(self):
        self.protocol = self.drive_data['protocol'][0]
        self.either_port = self.drive_data['port'][0]
        self.src_port = ""
        self.dst_port = ""

        # ip/subnet <redacted-ip>/32 or <redacted-ip>-220
        self.either_ip = ""
        self.src_ip =(lab_credentials.get('ip_0684') + "/32")
        self.dst_ip = self.drive_data['ip'][0]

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

        self.notes = 'verify '

        self.confidence = 100
        self.policy = 'Route'

    def configACLPolicy(self):
        self.deleteACLPolicies()
        self.step.genStep('Add ACL policy on spa.')
        self.spsessions[0].execute(
            'access-list %s 10 permit matchstr either_dns:%s,either_geo:"%s",src_ip:%s,dst_ip:%s,'
            'protocol:%s,either_port:%s' % (self.aclname, self.either_dns, self.either_geo,
                                            self.src_ip, self.dst_ip,  self.protocol, self.either_port))
        time.sleep(3)
        self.isAclConfigured = True

    def updateRoutePolicy(self):
        self.step.genStep('Update route policy on spa.')
        deleteRoutePolicies(self.spsessions[0])
        self.spsessions[0].execute('route-map map1 10 match acl %s' % self.aclname)
        self.spsessions[0].execute('route-map map1 10 set auto-optimize if-down pass-through')
        time.sleep(3)

    def sendTrafficNotGoCompound(self):
        self.pinging(self.drive_data['domain'][1])
        self.__verifyACLFlow(self.appName)
        pingAbort(self.tga)
        time.sleep(3)

    def __verifyACLFlow(self, exp_application, exp_priority='10'):
        """
        Verify flow application is correctly by checking flow details.
        "Priority in Map", "Application"
        :param exp_application:
        :param exp_priority:
        :return:
        """
        details = self.__getFlowDetails(self.tga['datapath_ip'], self.drive_data['ip'][2], '0', self.sps[0])
        act_application = details['General']['Route']['Application']
        self.step.genInfo("Verify flow details-Application is %s" % exp_application)
        assert_equal(act_application, exp_application)

        if self.beyond819:
            act_priority = details['General'][self.policy]['Priority in Map (ACL)']
        else:
            act_priority = details['General'][self.policy]['Priority in Map']
        self.step.genInfo("Verify flow details-Priority in Map: Actual: %s, Expected: %s." % (
            act_priority, exp_priority))
        assert_equal(act_priority, exp_priority)

    def __getFlowDetails(self, src_ip, dst_ip, port, sp):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo(flows)
        flow = \
            [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])][0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def after(self):
        deleteRoutePolicies(self.spsessions[0])
        self.deleteACLPolicies()

    def test_app_compound_rules_acl_same_match_criteria(self):
        self.createAppDefinition()
        self.verifyAppDefinitionOnGMS()
        self.verifyAppDefinitionOnAppliance()
        self.configRoutePolicy()
        self.sendTraffic()
        self.configACLPolicy()
        self.updateRoutePolicy()
        #self.sendTrafficNotGoCompound()
        self.sendTraffic()
        self.disableAppDefinition()