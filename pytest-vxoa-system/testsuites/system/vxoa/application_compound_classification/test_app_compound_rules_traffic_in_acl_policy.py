import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.application_compound_classification,
    pytest.mark.test_app_compound_rules_traffic_in_acl_policy
]
class TestAppCompoundRulesTrafficInACLPolicy(SystemVxoaAppCompoundClassificationTemp,TestCase):
    """
    VXOA-41376: Use the compound rule in access list and check if  its working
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

        self.notes = 'verify the compound rule in acl-policy'

        self.confidence = 100
        self.policy = 'Route'

    def configPolicy(self):
        self.configACLPolicy()
        self.configRoutePolicy()
        self.isAclConfigured = True

    def configRoutePolicy(self):
        self.step.genStep('Add route policy on spa.')
        self.spsessions[0].execute('route-map map1 10 match acl %s' % self.aclname)
        self.spsessions[0].execute('route-map map1 10 set auto-optimize if-down pass-through')
        time.sleep(3)

    def after(self):
        deleteRoutePolicies(self.spsessions[0])
        self.deleteACLPolicies()

    def test_app_compound_rules_traffic_in_acl_policy(self):
        self.systemVxoaAppCompoundClassificationNoChangeAppTemp()