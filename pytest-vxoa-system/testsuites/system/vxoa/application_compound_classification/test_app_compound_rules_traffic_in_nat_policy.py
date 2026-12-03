import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.application_compound_classification,
    pytest.mark.test_app_compound_rules_traffic_in_nat_policy
]
class TestAppCompoundRulesTrafficInNATPolicy(SystemVxoaAppCompoundClassificationTemp,TestCase):
    """
    VXOA-41380: Use the compound rule in nat-policies and check if  its working
    author: Roxanne

    Bug: VXOA-44159 Compound rule in NAT-policy works wrong
    Bug: VXOA-30178 application names cannot be used in NAT MAP
    Bug: VXOA-41836 Nat policies does not work for application and application groups match criteria

    Verify the nat info is not empty, ignore the priority and map name
    """

    def init(self):
        self.protocol = self.drive_data['protocol'][0]
        self.either_port = self.drive_data['port'][0]
        self.src_port = ""
        self.dst_port = ""

        # ip/subnet <redacted-ip>/32 or <redacted-ip>-220
        self.either_ip = (lab_credentials.get('ip_0659') + "/32")
        self.src_ip = ""
        self.dst_ip = ""

        # domain: use * in the beginning or end to match everything
        self.either_dns = ""
        self.src_dns = ""
        self.dst_dns = ""

        # service
        self.either_address_map = ""
        self.src_address_map = ""
        self.dst_address_map = ""

        self.either_geo = ""
        self.src_geo = ""
        self.dst_geo = ""

        self.interface = ""
        self.dscp = ""

        self.notes = 'verify the compound rule confidence in nat-policies'

        self.confidence = 100
        self.policy = 'NAT'

    def before(self):
        self.createTunnels()

    def configPolicy(self):
        self.configNatPolicy()

    def sendTrafficByPing(self):
        self.pinging(self.tgc['datapath_ip'])
        self.verifyPingFlow(self.appName)
        pingAbort(self.tga)
        time.sleep(3)

    def after(self):
        self.deleteNatPolicies()
        deleteTunnel(self.spsessions)

    def test_app_compound_rules_traffic_in_nat_policy(self):
        self.systemVxoaAppCompoundClassificationNoChangeAppTemp()