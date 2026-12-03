import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_best_internet_breakout,
    pytest.mark.test_00_ipv6_segmentation_best_internet_breakout_setup
]
class Test_00_passthrough_traffic_with_snat_setup(SystemVxoaIPv6SegmentationTemp,TestCase):
    """
    VXOA-:
    Description:setup for IPv6 Segmentation..
    Supported Version:<redacted-ip>+
    author: Jkumar

    steps:
        1.  Add Segments..
        2. Update default IPSLA destination list.
        3. Add labels.

    """

    def setUp(self):
        self.init()
        self.segments=['ADMIN','CLIENT']
        self.post_data = {
            "enableIpslaRuleOrchestration": True,
            "type": "ip-monitor",
            "destination": (lab_credentials.get('ip_3020') + ",") + lab_credentials.get('ipsla_host') + ",<redacted-ip>,"
                           (lab_credentials.get('ip6_0223')),
            "keepAliveInterval": 1,
            "upThreshold": 3,
            "downThreshold": 30,
            "interval": 30,
            "samplingWindow": 300,
            "upLoss": "0",
            "downLoss": "0",
            "upLatency": "0",
            "downLatency": "0",
            "metricCombination": "metric-or",
            "routeLabelId": "1"
        }

    def test_00_ipv6_segmentation_best_internet_breakout_setup(self):
        self.step.genStep('update default ipsla rule')
        postGmsRestSession(GmsRestURL.GMS_IPSLA, self.post_data)
        self.step.genStep('Delete segments and BIO')
        self.add_label(wan_label={"7": {"name": "MPLS2", "active": True, "topology": 0}})
        self.add_label(wan_label={"6": {"name": "INET2", "active": True, "topology": 0}})
        self.add_label(wan_label={"8": {"name": "INET3", "active": True, "topology": 0}})
        self.add_label(wan_label={"9": {"name": "INET4", "active": True, "topology": 0}})
        self.enable_vrf()
        self.add_segments(segments=self.segments)

    def tearDown(self):
        pass