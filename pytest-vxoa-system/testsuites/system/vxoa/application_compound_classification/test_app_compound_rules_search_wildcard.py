import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.application_compound_classification,
    pytest.mark.test_app_compound_rules_search_wildcard
]
class TestAppCompoundRulesSearchWildcard(SystemVxoaAppCompoundClassificationTemp,TestCase):
    """
    VXOA-41384: Verify that the UDAs are displayed in search millions of applications search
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
        self.either_address_map = self.drive_data['address_map'][0]
        self.src_address_map = ""
        self.dst_address_map = ""

        self.either_geo = self.drive_data['geo_location'][0]
        self.src_geo = ""
        self.dst_geo = ""

        self.interface = ""
        self.dscp = ""

        self.notes = 'verify the compound rule in search millions of applications'

        self.confidence = 10

    def searchApplication(self, pattern):
        self.step.genStep("Search application with %s." % pattern)
        searchWildcard = {
            "limit": 0,
            "pattern": pattern
        }
        searchResult = postGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_WILDCARD_POST, searchWildcard)
        assert_true([x for x in searchResult if pattern in x] != [])
        self.step.genInfo("%s is in %s" % (pattern, searchResult))

    def test_app_compound_rules_search_wildcard(self):
        self.createAppDefinition()
        self.verifyAppDefinitionOnGMS()
        self.searchApplication(self.compound_name)
        self.searchApplication(self.compound_name[1:])
