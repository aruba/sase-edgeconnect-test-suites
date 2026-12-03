import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.bgp_nfr,
    pytest.mark.systemtest_vxoa_61799,
    pytest.mark.systemtest_bgp_enhancements,
    pytest.mark.test_zz_bgp_vrf_nfr_teardown
]
class test_zz_bgp_vrf_nfr_teardown(SystemVxoaBGPvrf, TestCase):
    '''
    #Remove BIO
    #Assign all interface vrf to Default
    #Disable BGP in the appliance and VRs
    author: sselvarajan
    '''
    def init(self):
        self.vr_names=[]
        self.tg_names=[]
        self.appliance = ApMgmGlobals.getApplianceByIndex('b')
        self.appliance_b = ApMgmGlobals.getApplianceByIndex('a')
        self.DefaultSeg_id = self.get_segment_id(segment="Default")
        self.vr_names = ['VR4', 'VR5']

    def test_zz_bgp_vrf_teardown(self):
        self.removeBIO()
        self.Update_vrf_deployment(self.appliance, "lan2", self.DefaultSeg_id)
        self.Update_vrf_deployment(self.appliance_b, "lan1", self.DefaultSeg_id)
        self.delete_segments()
        self.disable_vrf()
        self.DeleteBGPNeighbor(self.appliance, '')
        self.DisableBGP(self.appliance)
        self.step.genStep("Clear BGP configuration on VRs")
        self.clear_bgp(VR=self.vrs[0])
        self.clear_bgp(VR=self.vrs[1])
