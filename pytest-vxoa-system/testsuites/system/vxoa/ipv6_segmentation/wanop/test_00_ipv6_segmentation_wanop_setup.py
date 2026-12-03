import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_wanop,
    pytest.mark.test_00_ipv6_segmentation_wanop_setup
]
class Test_00_ipv6_segmentation_wanop_setup(SystemVxoaIPv6SegmentationTemp,TestCase):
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
        self.wan_intfs = ['wan0','wan1']
        self.labels = ["MPLS1","INET1"]
        self.add_label(wan_label={"7": {"name": "MPLS2", "active": True, "topology": 0}})
        self.add_label(wan_label={"6": {"name": "INET2", "active": True, "topology": 0}})
        self.add_label(wan_label={"8": {"name": "INET3", "active": True, "topology": 0}})
        self.add_label(wan_label={"9": {"name": "INET4", "active": True, "topology": 0}})


    def test_00_ipv6_segmentation_wanop_setup(self):
        self.enable_vrf()
        self.add_segments(segments=self.segments)
        self.configure_boost(10000)
        self.update_deployment_profile_vrf(sp=self.sps[0],all_update=False,
                                           interfaces=self.wan_intfs,  label_update=True, labels=self.labels)
        self.update_deployment_profile_vrf(sp=self.sps[1],all_update=False,
                                           interfaces=self.wan_intfs, label_update=True, labels=self.labels)
        self.enable_subnet_sharing_per_vrf(sps=self.sps, vrf=self.vrf[0])
    def configure_boost(self, boostBW):
        for sp in self.sps:
            dep_profile = applianceGetBySp(RestURL.DEPLOYMENT, sp)
            dep_profile['sysConfig']['license']['ecBoost'] = True
            dep_profile['sysConfig']['license']['ecBoostBW'] = boostBW
            appliancePostBySp(RestURL.DEPLOYMENT, dep_profile, sp)
        return

    def tearDown(self):
        pass

