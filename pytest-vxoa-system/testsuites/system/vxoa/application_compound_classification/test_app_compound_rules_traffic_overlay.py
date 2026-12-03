import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.application_compound_classification,
    pytest.mark.test_app_compound_rules_traffic_overlay
]
class TestAppCompoundRulesTrafficOverlay(SystemVxoaAppCompoundClassificationTemp,TestCase):
    """
    VXOA-41424: Use the compound app in QOS and shape the traffic using BIO(overlay)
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
        self.dscp = self.drive_data['dscp'][0]

        self.notes = 'verify the compound rule in overlay'

        # 0-100 default built-in application: 50, 75
        self.confidence = 100

        self.policy = 'QoS'

    def configPolicy(self):
        self.__createOverlay()
        self.isAclConfigured = True

    def __createOverlay(self):
        ol = genRandomChar("alphabet", 8)
        acl_ol= "Overlay_" + ol
        self.step.genStep("Add a new overlay '%s' in GMS Business Intent Overlays page." % ol)
        data =\
        {
            "name": ol,
            "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
            "match": {
            "overlayAcl": "{\"data\":{\"%s\":{\"entry\":{\"1000\":{\"application\":\"%s\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % (acl_ol, self.compound_name)},
            "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
            "wanPorts": {"primary": ["1"], "backup": [], "multiCrossConnect": {}},
            "bondingPolicy": 2,
            "useBackupOnBrownout": False,
            "trafficClass": "4",
            "tunnelUsagePolicy": {"1": {"condition": 1, "links": ["1-1"]}, "2": {"condition": 2, "links": ["1-1"]}},
            "boostTraffic": False,
            "overlayFallbackOption": "3",
            "lanDscp": "be",
            "wanDscp": "be"
        }

        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)

        #self.step.genStep("Verify overlay(count:1)/underlay(count:1) tunnels are applied by overlay.")
        #self.verifyTunnelsUpCount(self.spsessions[0], max_tun=2)

    def sendTrafficByPing(self):
        self.pinging(self.drive_data['domain'][1])
        self.verifyPingFlow(exp_application=self.appName, exp_priority='20000')
        pingAbort(self.tga)
        time.sleep(3)

    def after(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

    def test_app_compound_rules_traffic_overlay(self):
        self.systemVxoaAppCompoundClassificationNoChangeAppTemp()