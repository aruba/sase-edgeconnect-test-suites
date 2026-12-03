import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_wanop,
    pytest.mark.test_99_ipv6_segmentation_wanop_teardown
]
class Test_99_ipv6_segmentation_wanop_teardown(SystemVxoaIPv6SegmentationTemp,TestCase):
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


    def test_99_ipv6_segmentation_wanop_teardown(self):
        self.step.genStep('update default ipsla rule')
        self.step.genStep('Delete segments ')
        self.delete_segments(seg_id="all")
        self.configure_boost(0)
        self.step.genStep('update default depo page')
        self.update_deployment_profile_vrf(sp=self.sps[0],all_update=False,
                                           interfaces=self.wan_intfs,  label_update=True, labels=["NoLabel","NoLabel"])
        self.update_deployment_profile_vrf(sp=self.sps[1],all_update=False,
                                           interfaces=self.wan_intfs, label_update=True, labels=["NoLabel","NoLabel"])

    def configure_boost(self, boostBW):
        for sp in self.sps:
            dep_profile = applianceGetBySp(RestURL.DEPLOYMENT, sp)
            dep_profile['sysConfig']['license']['ecBoost'] = False
            dep_profile['sysConfig']['license']['ecBoostBW'] = boostBW
            appliancePostBySp(RestURL.DEPLOYMENT, dep_profile, sp)
        return

    def tearDown(self):
        pass

