import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp
pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_ipsla,
    pytest.mark.test_00_ipv6_segmentation_ipsla_setup
]
class Test_00_ipv6_segmentation_ipf_setup(SystemVxoaIPv6SegmentationTemp,TestCase):
    """
    VXOA-:
    Description:setup for IPv6 Segmentation..
    Supported Version:<redacted-ip>+
    author: Jkumar

    steps:
        1.  Add Segments..

    """

    def setUp(self):
        self.init()
        self.segments=['ADMIN','CLIENT']

        self.post_data={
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




    def test_00_ipv6_segmentation_ipsla_setup(self):
        self.step.genStep('update default ipsla rule')
        postGmsRestSession(GmsRestURL.GMS_IPSLA, self.post_data)
        self.step.genStep('Delete segments and add')
        self.delete_segments()
        self.enable_vrf()
        self.add_segments(segments=self.segments)


    def tearDown(self):
        pass