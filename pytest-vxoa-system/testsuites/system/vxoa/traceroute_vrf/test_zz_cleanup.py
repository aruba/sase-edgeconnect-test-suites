import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_zz_cleanup,
    pytest.mark.traceroute_vrf
]
class test_zz_cleanup(SystemVxoaBGPvrf, TestCase):
    '''
    #Remove BIO
    #Assign all interface vrf to Default
    author: vnatarajan
    '''
    def init(self):
        self.vr_names=[]
        self.tg_names=[]

    def test_zz_cleanup(self):
        self.removeBIO()
        #self.update_deployment_profile_vrf(self.sps[0],vrfs=self.drive_data['vrf_cleanup']) 
        #self.update_deployment_profile_vrf(self.sps[1],interfaces=self.drive_data['ecvb_interfaces'],labels=self.drive_data['ecvb_labels'],vrfs=self.drive_data['vrf_cleanup'])
        self.delete_segments()
        self.disable_vrf()


